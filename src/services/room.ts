import Taro from '@tarojs/taro'
import { useGameStore } from '../store/gameStore'

// Initialize Cloud Database
// Ensure Taro.cloud.init() is called in app.ts
const getDb = () => Taro.cloud.database()
const getCmd = () => Taro.cloud.database().command

// Helper to get or create a persistent User ID
const getUserId = () => {
  let userId = Taro.getStorageSync('userId')
  if (!userId) {
    userId = 'user_' + Math.random().toString(36).substr(2, 9)
    Taro.setStorageSync('userId', userId)
  }
  return userId
}

// Cleanup old data
const cleanUpOldData = async () => {
  const db = getDb()
  const _ = getCmd()

  // Define expiration time (e.g., 24 hours ago)
  const expirationTime = new Date(Date.now() - 24 * 60 * 60 * 1000)

  try {
    // Note: Client-side bulk delete is usually restricted. 
    // This is a "best effort" cleanup that works if the user is the creator 
    // or if permissions allow.

    // 1. Find old rooms
    const { data: oldRooms } = await db.collection('rooms')
      .where({
        created_at: _.lt(expirationTime)
      })
      .get()

    if (oldRooms.length > 0) {
      const roomIds = oldRooms.map(r => r._id)
      console.log('Cleaning up rooms:', roomIds)

      // Since we can't do bulk delete easily in client without cloud functions,
      // we iterate. This is slow but acceptable for a small app.
      for (const roomId of roomIds) {
        // Delete room
        await db.collection('rooms').doc(roomId).remove()

        // Delete players
        await db.collection('players').where({ room_id: roomId }).remove()

        // Delete game states
        await db.collection('game_states').where({ room_id: roomId }).remove()

        // Delete votes
        await db.collection('votes').where({ room_id: roomId }).remove()
      }
    }
  } catch (err) {
    console.error('Cleanup failed:', err)
    // Ignore errors, it's a background task
  }
}

export const createRoom = async (mode: '4v4' | '5v5', nickname: string) => {
  try {
    console.log('Creating room with mode:', mode)
    // Trigger cleanup asynchronously
    cleanUpOldData()

    const db = getDb()
    const userId = getUserId()

    // 1. Create/Update User
    // Query by our custom uid field
    const { data: users } = await db.collection('users').where({ uid: userId }).get()

    let userProfile
    if (users.length === 0) {
      const newUser = {
        uid: userId,
        nickname,
        avatar_url: '',
        created_at: db.serverDate()
      }
      const res = await db.collection('users').add({ data: newUser })
      // CRITICAL: Ensure we store the same ID format as we query later
      userProfile = { ...newUser, id: userId, _id: res._id }
    } else {
      userProfile = { ...users[0], id: userId, _id: users[0]._id }
      if (userProfile.nickname !== nickname) {
        await db.collection('users').doc(userProfile._id).update({ data: { nickname } })
        userProfile.nickname = nickname
      }
    }

    useGameStore.getState().setUser(userProfile)

    // 2. Create Room
    const roomCode = Math.floor(100000 + Math.random() * 900000).toString()
    const newRoom = {
      room_code: roomCode,
      mode,
      host_id: userId,
      current_phase: 'lobby',
      created_at: db.serverDate(),
      scores: {} // Initialize scores
    }
    const roomRes = await db.collection('rooms').add({ data: newRoom })
    const roomId = roomRes._id

    // 3. Add Host as Player
    const newPlayer = {
      room_id: roomId,
      user_id: userId, // Storing custom uid string
      role: 'none',
      is_ready: true,
      team: 'none', // Initialize team
      created_at: db.serverDate()
    }
    await db.collection('players').add({ data: newPlayer })

    // 4. Create Game State
    await db.collection('game_states').add({
      data: {
        room_id: roomId,
        phase: 'lobby',
        is_active: true,
        timer_seconds: 0,
        created_at: db.serverDate()
      }
    })

    // Set initial state including mode
    useGameStore.getState().setRoom(roomId, roomCode, mode)
    return { roomId, roomCode }

  } catch (error) {
    console.error('Create Room Error:', error)
    throw error
  }
}

export const joinRoom = async (roomCode: string, nickname: string) => {
  try {
    // Also trigger cleanup on join
    cleanUpOldData()

    const db = getDb()
    const userId = getUserId()

    // 1. User Profile
    const { data: users } = await db.collection('users').where({ uid: userId }).get()
    let userProfile
    if (users.length === 0) {
      const newUser = { uid: userId, nickname, avatar_url: '', created_at: db.serverDate() }
      const res = await db.collection('users').add({ data: newUser })
      // FIX: Consistent ID usage
      userProfile = { ...newUser, id: userId, _id: res._id }
    } else {
      userProfile = { ...users[0], id: userId, _id: users[0]._id }
      if (userProfile.nickname !== nickname) {
        await db.collection('users').doc(userProfile._id).update({ data: { nickname } })
        userProfile.nickname = nickname
      }
    }
    useGameStore.getState().setUser(userProfile)

    // 2. Find Room
    const { data: rooms } = await db.collection('rooms').where({ room_code: roomCode }).get()
    if (rooms.length === 0) throw new Error('Room not found')
    const room = rooms[0]
    const roomId = room._id

    // Check if game has already started
    if (room.current_phase && room.current_phase !== 'lobby') {
      throw new Error('游戏已开始，无法加入')
    }

    // 3. Check room capacity
    const { total: playerCount } = await db.collection('players').where({ room_id: roomId }).count()
    const limit = room.mode === '5v5' ? 10 : 8

    // Check if already joined to avoid double counting self
    const { data: existingPlayers } = await db.collection('players')
      .where({ room_id: roomId, user_id: userId })
      .get()

    if (existingPlayers.length === 0) {
      if (playerCount >= limit) {
        throw new Error(`房间已满 (上限${limit}人)`)
      }

      await db.collection('players').add({
        data: {
          room_id: roomId,
          user_id: userId,
          role: 'none',
          is_ready: false,
          team: 'none',
          created_at: db.serverDate()
        }
      })
    }

    useGameStore.getState().setRoom(roomId, room.room_code, room.mode as '4v4' | '5v5')
    return { roomId, roomCode: room.room_code }

  } catch (error) {
    console.error('Join Room Error:', error)
    throw error
  }
}

export const addBot = async (roomId: string) => {
  const db = getDb()

  // Robustness: Check capacity before adding bot
  // Fetch room mode first
  const { data: rooms } = await db.collection('rooms').doc(roomId).get()
  if (!rooms) throw new Error('Room not found')
  const room = rooms

  if (room.current_phase && room.current_phase !== 'lobby') {
    throw new Error('游戏已开始，无法添加机器人')
  }

  const limit = room.mode === '5v5' ? 10 : 8
  const { total: playerCount } = await db.collection('players').where({ room_id: roomId }).count()

  if (playerCount >= limit) {
    Taro.showToast({ title: '房间已满', icon: 'none' })
    return
  }

  const botId = 'bot_' + Math.random().toString(36).substr(2, 9)
  const botName = '机器人' + Math.floor(Math.random() * 100)

  // 1. Create Bot User
  // We must create a user doc because subscribeToRoom joins players with users collection
  const newUser = {
    uid: botId,
    nickname: botName,
    avatar_url: '',
    created_at: db.serverDate()
  }
  await db.collection('users').add({ data: newUser })

  // 2. Add Bot Player
  const newPlayer = {
    room_id: roomId,
    user_id: botId,
    role: 'none',
    is_ready: true, // Bots are always ready
    team: 'none',
    created_at: db.serverDate()
  }
  await db.collection('players').add({ data: newPlayer })
}

export const subscribeToRoom = (roomId: string) => {
  const db = getDb()
  const _ = getCmd()

  // Watch Room Info (for mode)
  const roomWatcher = db.collection('rooms').doc(roomId).watch({
    onChange: (snapshot) => {
      if (snapshot.docs.length > 0) {
        const room = snapshot.docs[0]
        // Ensure we don't overwrite with undefined if field is missing temporarily
        const mode = (room.mode as '4v4' | '5v5') || useGameStore.getState().roomMode
        useGameStore.getState().setRoom(room._id, room.room_code, mode)
        if (room.scores) {
          useGameStore.getState().setScores(room.scores)
        }
      }
    },
    onError: (err) => console.error('Room Watch Error', err)
  })

  // Watch Players
  let updateSeq = 0 // Local sequence number to handle race conditions

  const playerWatcher = db.collection('players')
    .where({ room_id: roomId })
    .watch({
      onChange: async (snapshot) => {
        const currentSeq = ++updateSeq // Increment and capture current sequence

        // We need to join with users manually since Cloud DB doesn't support join in watch
        const players = snapshot.docs.map(doc => ({ ...doc, id: doc._id }))

        // Get unique user IDs
        const userIds = [...new Set(players.map(p => p.user_id))]
        if (userIds.length > 0) {
          const { data: users } = await db.collection('users').where({
            uid: _.in(userIds)
          }).get()

          // Race Condition Check:
          // If updateSeq has changed while we were awaiting the users query,
          // it means a newer snapshot has arrived. We should discard this stale update.
          if (currentSeq !== updateSeq) {
            console.log('Discarding stale player update', currentSeq, 'latest is', updateSeq)
            return
          }

          const usersMap = {}
          users.forEach(u => usersMap[u.uid] = u)

          const playersWithUser = players.map(p => ({
            ...p,
            user: usersMap[p.user_id] || { nickname: 'Unknown' }
          }))

          useGameStore.getState().setPlayers(playersWithUser as any)

          // Check my role
          const userId = Taro.getStorageSync('userId') // Use local storage ID directly for reliable matching
          const myPlayer = playersWithUser.find(p => p.user_id === userId)
          if (myPlayer) {
            useGameStore.getState().setMyRole(myPlayer.role)
          }
        }
      },
      onError: (err) => console.error('Player Watch Error', err)
    })

  // Watch Game State
  const stateWatcher = db.collection('game_states')
    .where({ room_id: roomId })
    .watch({
      onChange: (snapshot) => {
        if (snapshot.docs.length > 0) {
          const state = snapshot.docs[0]
          useGameStore.getState().setGameState({ ...state, id: state._id } as any)
        }
      },
      onError: (err) => console.error('State Watch Error', err)
    })

  // Watch Votes
  const voteWatcher = db.collection('votes')
    .where({ room_id: roomId })
    .watch({
      onChange: (snapshot) => {
        const votes = snapshot.docs.map(doc => ({ ...doc, id: doc._id }))
        useGameStore.getState().setVotes(votes as any)
      },
      onError: (err) => console.error('Vote Watch Error', err)
    })

  return () => {
    roomWatcher.close()
    playerWatcher.close()
    stateWatcher.close()
    voteWatcher.close()
  }
}