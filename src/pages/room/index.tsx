import { View, Text, Button } from '@tarojs/components'
import Taro, { useRouter } from '@tarojs/taro'
import { useEffect, useState } from 'react'
import { useGameStore } from '../../store/gameStore'
import { subscribeToRoom, addBot } from '../../services/room'
import { setReady, startGame, submitVote, nextPhase, revealResults, resetGame } from '../../services/game'

export default function Room() {
  const router = useRouter()
  const roomId = router.params.roomId || ''

  const {
    user,
    players,
    gameState,
    roomCode,
    roomMode,
    myRole,
    votes
  } = useGameStore()

  // State hooks must be declared at the top level
  const [viewedRole, setViewedRole] = useState(false)
  const [selectedVoteId, setSelectedVoteId] = useState<string | null>(null)

  // Debug log to check data state
  console.log('Room Render:', { user, players, gameState, votes, roomMode })

  useEffect(() => {
    if (roomId) {
      const unsubscribe = subscribeToRoom(roomId)
      return () => {
        unsubscribe()
      }
    }
  }, [roomId])

  // Phase Renderers
  const renderLobby = () => {
    // 1. Check if user is logged in
    const myPlayer = user && players.find(p => p.user_id === user.id)

    // 2. Check if user is host (first player in list usually)
    const isHost = players.length > 0 && user && players[0].user_id === user.id

    const allReady = players.length > 0 && players.every(p => p.is_ready)

    // Determine total slots based on mode (default to 8 if unknown)
    const is5v5 = roomMode === '5v5'
    const totalSlots = is5v5 ? 10 : 8
    const gridCols = is5v5 ? 'repeat(5, 1fr)' : 'repeat(4, 1fr)'

    // Check if room is full
    const isFull = players.length >= totalSlots

    return (
      <View style={{ minHeight: '100vh', padding: '20px', backgroundColor: '#f5f5f5', display: 'flex', flexDirection: 'column' }}>
        <View style={{ backgroundColor: 'white', padding: '30px', borderRadius: '15px', marginBottom: '30px', textAlign: 'center', boxShadow: '0 2px 10px rgba(0,0,0,0.05)' }}>
          <Text style={{ fontSize: '14px', color: '#888', display: 'block', marginBottom: '10px' }}>
            房间码 ({is5v5 ? '5v5' : '4v4'})
          </Text>
          <Text style={{ fontSize: '48px', fontWeight: 'bold', color: '#333', letterSpacing: '5px' }}>{roomCode}</Text>
        </View>

        <View style={{
          display: 'grid',
          gridTemplateColumns: gridCols,
          gap: '10px',
          marginBottom: '100px'
        }}>
          {players.map(player => (
            <View key={player.id} style={{ display: 'flex', flexDirection: 'column', alignItems: 'center' }}>
              <View style={{
                width: '40px',
                height: '40px',
                borderRadius: '20px',
                backgroundColor: player.is_ready ? '#4caf50' : '#ddd',
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'center',
                marginBottom: '5px',
                border: '2px solid white',
                boxShadow: '0 2px 5px rgba(0,0,0,0.1)'
              }}>
                <Text style={{ color: 'white', fontWeight: 'bold', fontSize: '16px' }}>
                  {player.user?.nickname?.[0] || '?'}
                </Text>
              </View>
              <Text style={{ fontSize: '10px', color: '#666', width: '100%', textAlign: 'center', overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap' }}>
                {player.user?.nickname || '未知'}
              </Text>
            </View>
          ))}
          {/* Placeholders */}
          {Array.from({ length: Math.max(0, totalSlots - players.length) }).map((_, i) => (
            <View key={i} style={{ display: 'flex', flexDirection: 'column', alignItems: 'center', opacity: 0.3 }}>
              <View style={{ width: '40px', height: '40px', borderRadius: '20px', border: '2px dashed #ccc', marginBottom: '5px' }} />
              <Text style={{ fontSize: '10px', color: '#999' }}>等待中</Text>
            </View>
          ))}
        </View>

        {/* Bottom Bar */}
        <View style={{
          position: 'fixed',
          bottom: 0,
          left: 0,
          width: '100%',
          padding: '20px',
          paddingBottom: '40px', // Extra padding for safe area
          backgroundColor: 'white',
          boxSizing: 'border-box',
          boxShadow: '0 -2px 10px rgba(0,0,0,0.05)',
          zIndex: 100
        }}>
          {!myPlayer && !isHost && <Text style={{ textAlign: 'center', display: 'block', color: '#999' }}>正在同步玩家信息...</Text>}

          {isHost && (
            <Button
              style={{
                backgroundColor: isFull ? '#eee' : 'white',
                color: isFull ? '#999' : '#666',
                border: '1px solid #ddd',
                marginBottom: '10px',
                borderRadius: '25px',
                fontSize: '14px'
              }}
              onClick={() => addBot(roomId)}
              disabled={isFull}
            >
              {isFull ? '房间已满' : '+ 添加机器人 (调试)'}
            </Button>
          )}

          {myPlayer ? (
            <Button
              style={{
                backgroundColor: myPlayer.is_ready ? '#9e9e9e' : '#2196f3',
                color: 'white',
                marginBottom: '10px',
                borderRadius: '25px'
              }}
              onClick={() => setReady(myPlayer.id, !myPlayer.is_ready)}
            >
              {myPlayer.is_ready ? '取消准备' : '准备'}
            </Button>
          ) : null}

          {isHost ? (
            <Button
              style={{
                backgroundColor: (allReady && isFull) ? '#4caf50' : '#a5d6a7',
                color: 'white',
                borderRadius: '25px'
              }}
              onClick={async () => {
                try {
                  await startGame(roomId, roomMode || '4v4')
                } catch (e) {
                  Taro.showToast({ title: e.message, icon: 'none' })
                }
              }}
              disabled={!allReady || !isFull}
            >
              {!isFull ? '人数不足' : '开始游戏 (房主)'}
            </Button>
          ) : null}
        </View>
      </View>
    )
  }

  const renderRoleAssignment = () => {
    const isHost = players.length > 0 && players[0].user_id === user?.id
    const myPlayer = players.find(p => p.user_id === user?.id)
    const myTeam = myPlayer?.team
    const teammates = players.filter(p => p.team === myTeam && p.id !== myPlayer?.id)

    return (
      <View style={{ minHeight: '100vh', padding: '20px', backgroundColor: '#333', display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center' }}>
        <Text style={{ color: 'white', fontSize: '24px', marginBottom: '40px', fontWeight: 'bold' }}>身份确认</Text>

        <View
          onClick={() => setViewedRole(true)}
          style={{
            width: '260px',
            height: '360px',
            backgroundColor: viewedRole ? (myRole === 'spy' ? '#e53935' : '#1e88e5') : '#424242',
            borderRadius: '20px',
            display: 'flex',
            flexDirection: 'column',
            alignItems: 'center',
            justifyContent: 'center',
            marginBottom: '40px',
            transition: 'all 0.3s',
            boxShadow: '0 10px 30px rgba(0,0,0,0.3)',
            padding: '20px',
            boxSizing: 'border-box'
          }}
        >
          {viewedRole ? (
            <>
              <Text style={{ color: 'white', fontSize: '40px', fontWeight: 'bold', marginBottom: '20px' }}>
                {myRole === 'spy' ? '内鬼' : '特工'}
              </Text>
              <View style={{ backgroundColor: 'rgba(0,0,0,0.2)', padding: '15px', borderRadius: '10px', width: '100%' }}>
                <Text style={{ color: 'white', display: 'block', marginBottom: '5px' }}>队伍: {myTeam}队</Text>
                <Text style={{ color: 'rgba(255,255,255,0.8)', fontSize: '12px' }}>队友: {teammates.map(p => p.user?.nickname).join(', ')}</Text>
              </View>
            </>
          ) : (
            <Text style={{ color: 'rgba(255,255,255,0.5)', fontSize: '18px' }}>点击翻开</Text>
          )}
        </View>

        {viewedRole && isHost && (
          <Button
            style={{ width: '80%', backgroundColor: 'white', color: '#333', borderRadius: '25px' }}
            onClick={() => nextPhase(roomId, 'discussion')}
          >
            进入讨论
          </Button>
        )}
      </View>
    )
  }

  const renderVoting = () => {
    const isHost = players.length > 0 && players[0].user_id === user?.id
    const myPlayer = players.find(p => p.user_id === user?.id)
    const myTeam = myPlayer?.team
    const targetPlayers = players.filter(p => p.team === myTeam)

    // Check if I have voted
    const hasVoted = votes.some(v => v.voter_id === myPlayer?.id)

    // Count votes for display
    const voteCounts = {}
    votes.forEach(v => {
      voteCounts[v.target_id] = (voteCounts[v.target_id] || 0) + 1
    })

    return (
      <View style={{ minHeight: '100vh', padding: '20px', backgroundColor: '#f5f5f5' }}>
        <View style={{ marginBottom: '30px', textAlign: 'center' }}>
          <Text style={{ fontSize: '24px', fontWeight: 'bold', display: 'block', color: '#333' }}>投票阶段</Text>
          <Text style={{ color: '#666', fontSize: '14px' }}>找出你队伍中的内鬼</Text>
        </View>

        <View style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '15px', paddingBottom: '100px' }}>
          {targetPlayers.map(p => {
            const isSelected = selectedVoteId === p.id
            const voteCount = voteCounts[p.id] || 0

            return (
              <View
                key={p.id}
                onClick={() => !hasVoted && setSelectedVoteId(p.id)}
                style={{
                  backgroundColor: isSelected ? '#ffebee' : 'white',
                  border: isSelected ? '2px solid #e53935' : '2px solid transparent',
                  borderRadius: '15px',
                  padding: '20px',
                  display: 'flex',
                  flexDirection: 'column',
                  alignItems: 'center',
                  boxShadow: '0 2px 5px rgba(0,0,0,0.05)',
                  opacity: hasVoted && !isSelected ? 0.6 : 1,
                  position: 'relative'
                }}
              >
                <View style={{ width: '50px', height: '50px', backgroundColor: '#eee', borderRadius: '25px', marginBottom: '10px', display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
                  <Text style={{ fontSize: '20px', color: '#666' }}>{p.user?.nickname?.[0]}</Text>
                </View>
                <Text style={{ fontSize: '14px', color: '#333' }}>{p.user?.nickname}</Text>

                {/* Show vote count if has voted */}
                {hasVoted && voteCount > 0 && (
                  <View style={{
                    position: 'absolute',
                    top: '10px',
                    right: '10px',
                    backgroundColor: '#e53935',
                    color: 'white',
                    width: '24px',
                    height: '24px',
                    borderRadius: '12px',
                    display: 'flex',
                    alignItems: 'center',
                    justifyContent: 'center',
                    fontSize: '12px',
                    fontWeight: 'bold'
                  }}>
                    {voteCount}
                  </View>
                )}
              </View>
            )
          })}
        </View>

        <View style={{ position: 'fixed', bottom: 0, left: 0, width: '100%', padding: '20px', backgroundColor: 'white', boxSizing: 'border-box', boxShadow: '0 -2px 10px rgba(0,0,0,0.05)' }}>
          {hasVoted ? (
            <Button
              style={{ backgroundColor: '#e0e0e0', color: '#999', borderRadius: '25px', marginBottom: '10px' }}
              disabled={true}
            >
              已投票，等待结果
            </Button>
          ) : (
            <Button
              style={{ backgroundColor: selectedVoteId ? '#e53935' : '#e0e0e0', color: 'white', borderRadius: '25px', marginBottom: '10px' }}
              disabled={!selectedVoteId}
              onClick={async () => {
                if (myPlayer && selectedVoteId) {
                  try {
                    await submitVote(roomId, myPlayer.id, selectedVoteId)
                    Taro.showToast({ title: '已投票', icon: 'success' })
                  } catch (e) {
                    Taro.showToast({ title: e.message, icon: 'none' })
                  }
                }
              }}
            >
              确认投票
            </Button>
          )}

          {isHost && (
            <Button
              style={{ backgroundColor: '#fff', color: '#666', border: '1px solid #ddd', borderRadius: '25px' }}
              onClick={() => revealResults(roomId)}
            >
              公布结果 (房主)
            </Button>
          )}
        </View>
      </View>
    )
  }

  const renderReveal = () => {
    // Check if user is host
    const isHost = players.length > 0 && players[0].user_id === user?.id

    // Group players by team
    const teamA = players.filter(p => p.team === 'A')
    const teamB = players.filter(p => p.team === 'B')

    // Calculate votes received per player
    const votesReceived = {}
    votes.forEach(v => {
      votesReceived[v.target_id] = (votesReceived[v.target_id] || 0) + 1
    })

    const renderPlayerRow = (p) => {
      const voteCount = votesReceived[p.id] || 0
      return (
        <View key={p.id} style={{ display: 'flex', justifyContent: 'space-between', padding: '12px 16px', backgroundColor: 'rgba(255,255,255,0.1)', borderRadius: '8px', marginBottom: '8px', alignItems: 'center' }}>
          <View style={{ display: 'flex', alignItems: 'center' }}>
            <Text style={{ fontSize: '14px', color: 'white', fontWeight: 'bold', marginRight: '10px' }}>{p.user?.nickname}</Text>
            {voteCount > 0 && (
              <View style={{ backgroundColor: '#e53935', borderRadius: '10px', padding: '2px 8px' }}>
                <Text style={{ color: 'white', fontSize: '10px', fontWeight: 'bold' }}>{voteCount}票</Text>
              </View>
            )}
          </View>
          <Text style={{ fontSize: '14px', fontWeight: 'bold', color: p.role === 'spy' ? '#ff5252' : '#448aff' }}>
            {p.role === 'spy' ? '内鬼' : '特工'}
          </Text>
        </View>
      )
    }

    return (
      <View style={{ minHeight: '100vh', padding: '20px', backgroundColor: '#333', paddingBottom: '100px' }}>
        <Text style={{ fontSize: '24px', fontWeight: 'bold', color: 'white', marginTop: '20px', marginBottom: '30px', textAlign: 'center' }}>结果揭晓</Text>

        <View style={{ marginBottom: '30px' }}>
          <View style={{ flexDirection: 'row', display: 'flex', alignItems: 'center', marginBottom: '10px' }}>
            <View style={{ width: '4px', height: '16px', backgroundColor: '#448aff', marginRight: '8px' }}></View>
            <Text style={{ color: 'white', fontSize: '16px', fontWeight: 'bold' }}>A 队</Text>
          </View>
          {teamA.map(renderPlayerRow)}
          {teamA.length === 0 && <Text style={{ color: '#666', fontSize: '12px' }}>无玩家</Text>}
        </View>

        <View style={{ marginBottom: '30px' }}>
          <View style={{ flexDirection: 'row', display: 'flex', alignItems: 'center', marginBottom: '10px' }}>
            <View style={{ width: '4px', height: '16px', backgroundColor: '#ff5252', marginRight: '8px' }}></View>
            <Text style={{ color: 'white', fontSize: '16px', fontWeight: 'bold' }}>B 队</Text>
          </View>
          {teamB.map(renderPlayerRow)}
          {teamB.length === 0 && <Text style={{ color: '#666', fontSize: '12px' }}>无玩家</Text>}
        </View>

        <View style={{ marginTop: '40px', display: 'flex', flexDirection: 'column', alignItems: 'center', gap: '15px' }}>
          {isHost ? (
            <Button
              style={{ width: '200px', backgroundColor: '#4caf50', color: 'white', borderRadius: '25px', fontWeight: 'bold', marginBottom: '15px' }}
              onClick={async () => {
                try {
                  await resetGame(roomId)
                } catch (e) {
                  Taro.showToast({ title: '重置失败', icon: 'none' })
                }
              }}
            >
              再来一局
            </Button>
          ) : (
            <Button
              style={{ width: '220px', backgroundColor: 'rgba(255,255,255,0.1)', color: '#999', borderRadius: '25px', marginBottom: '15px' }}
              disabled={true}
            >
              等待房主开始下一局...
            </Button>
          )}

          <Button
            style={{ width: '150px', backgroundColor: 'transparent', color: 'rgba(255,255,255,0.5)', fontSize: '14px' }}
            onClick={() => Taro.reLaunch({ url: '/pages/index/index' })}
          >
            返回首页
          </Button>
        </View>
      </View>
    )
  }

  if (!user || !gameState) return <View style={{ padding: '40px', textAlign: 'center', color: '#999' }}>加载中...</View>

  return (
    <View>
      {gameState.phase === 'lobby' && renderLobby()}
      {gameState.phase === 'role_assignment' && renderRoleAssignment()}
      {(gameState.phase === 'discussion' || gameState.phase === 'voting') && renderVoting()}
      {(gameState.phase === 'reveal' || gameState.phase === 'result') && renderReveal()}
    </View>
  )
}