import Taro from '@tarojs/taro'

export const setReady = async (playerId: string, isReady: boolean) => {
  const db = Taro.cloud.database()
  await db.collection('players').doc(playerId).update({
    data: { is_ready: isReady }
  })
}

export const startGame = async (roomId: string, mode: '4v4' | '5v5') => {
  const db = Taro.cloud.database()
  try {
    const { data: players } = await db.collection('players').where({ room_id: roomId }).get()

    // Robustness Check: Validate player count matches mode
    // The user explicitly requested strict limits.
    const expectedCount = mode === '5v5' ? 10 : 8
    
    // Allow a small margin of error or debug mode? 
    // The user complained about uneven teams (3 people), so we should enforce strict counts
    // unless it's clearly a debug scenario (e.g. 1 player).
    // However, since we have "Add Bot", users can always fill the room for testing.
    // So strict enforcement is better for avoiding bugs.
    
    if (!players || players.length !== expectedCount) {
        // Special case: If exactly 1 player, allow for ultra-fast debugging if needed? 
        // No, user wants robustness.
        throw new Error(`人数不足: ${mode}需要${expectedCount}人，当前${players?.length || 0}人`)
    }

    // Shuffle
    const shuffled = [...players].sort(() => Math.random() - 0.5)

    // Split teams
    // With strict count enforcement:
    // 4v4: 8 players. half=4. A=4, B=4.
    // 5v5: 10 players. half=5. A=5, B=5.
    const half = Math.ceil(shuffled.length / 2)
    const teamA = shuffled.slice(0, half)
    const teamB = shuffled.slice(half)

    // Double check split integrity
    if (teamA.length !== teamB.length) {
        throw new Error(`队伍分配不均: A队${teamA.length}人, B队${teamB.length}人`)
    }

    // Assign Roles
    // Ensure at least one spy if possible, or random
    const teamASpyIndex = Math.floor(Math.random() * teamA.length)
    const teamBSpyIndex = Math.floor(Math.random() * teamB.length)

    const updates: Promise<any>[] = []

    // Helper to push update promise
    const pushUpdate = (player: any, team: string, role: string) => {
      updates.push(
        db.collection('players').doc(player._id).update({
          data: { team, role }
        })
      )
    }

    // Explicitly iterate over the sliced arrays to ensure coverage
    teamA.forEach((p, idx) => pushUpdate(p, 'A', idx === teamASpyIndex ? 'spy' : 'good'))
    teamB.forEach((p, idx) => pushUpdate(p, 'B', idx === teamBSpyIndex ? 'spy' : 'good'))

    await Promise.all(updates)

    // Update Game State
    const { data: states } = await db.collection('game_states').where({ room_id: roomId }).get()
    if (states.length > 0) {
      await db.collection('game_states').doc(states[0]._id).update({
        data: { phase: 'role_assignment', timer_seconds: 60 }
      })
    }

  } catch (error) {
    console.error('Start Game Error', error)
    throw error
  }
}

export const submitVote = async (roomId: string, voterId: string, targetId: string) => {
  const db = Taro.cloud.database()
  // Check existing vote
  const { data: existingVotes } = await db.collection('votes')
    .where({ room_id: roomId, voter_id: voterId })
    .get()

  if (existingVotes.length > 0) {
    // Vote already exists, do not update (enforce one-time voting)
    // Throw error or handle in UI
    throw new Error('You have already voted')
  } else {
    await db.collection('votes').add({
      data: {
        room_id: roomId,
        voter_id: voterId,
        target_id: targetId,
        created_at: db.serverDate()
      }
    })
  }
}

export const nextPhase = async (roomId: string, nextPhase: string) => {
  const db = Taro.cloud.database()
  const { data: states } = await db.collection('game_states').where({ room_id: roomId }).get()
  if (states.length > 0) {
    await db.collection('game_states').doc(states[0]._id).update({
      data: { phase: nextPhase, timer_seconds: 60 }
    })
  }
}

export const revealResults = async (roomId: string) => {
  await nextPhase(roomId, 'reveal')
}

export const resetGame = async (roomId: string) => {
  const db = Taro.cloud.database()
  
  try {
    // 1. Reset Game State to 'lobby'
    const { data: states } = await db.collection('game_states').where({ room_id: roomId }).get()
    if (states.length > 0) {
      await db.collection('game_states').doc(states[0]._id).update({
        data: { phase: 'lobby', timer_seconds: 0 }
      })
    }

    // 2. Clear Votes
    // Try to delete all votes for this room
    const { data: votes } = await db.collection('votes').where({ room_id: roomId }).get()
    if (votes.length > 0) {
      const voteDeletes = votes.map(v => db.collection('votes').doc(v._id).remove())
      await Promise.all(voteDeletes)
    }

    // 3. Reset Players
    const { data: players } = await db.collection('players').where({ room_id: roomId }).get()
    
    const updates: Promise<any>[] = []
    
    for (const player of players) {
        // Check if bot (simple heuristic based on ID generation in addBot)
        const isBot = player.user_id && player.user_id.startsWith('bot_')
        
        updates.push(
            db.collection('players').doc(player._id).update({
                data: {
                    role: 'none',
                    team: 'none',
                    is_ready: isBot ? true : false // Keep bots ready, humans need to toggle ready again
                }
            })
        )
    }
    
    await Promise.all(updates)

  } catch (error) {
    console.error('Reset Game Error', error)
    throw error
  }
}