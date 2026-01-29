import { View, Text, Button, ScrollView, Textarea } from '@tarojs/components'
import Taro, { useRouter } from '@tarojs/taro'
import { useEffect, useState } from 'react'
import { useGameStore } from '../../store/gameStore'
import { subscribeToRoom, addBot } from '../../services/room'
import { setReady, startGame, submitVote, nextPhase, revealResults, resetGame, setMatchResult, importScores } from '../../services/game'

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
    votes,
    scores
  } = useGameStore()

  // Local State
  const [viewedRole, setViewedRole] = useState(false)
  const [selectedVoteId, setSelectedVoteId] = useState<string | null>(null)
  const [showScoreboard, setShowScoreboard] = useState(false)
  const [isRevealing, setIsRevealing] = useState(false)

  useEffect(() => {
    setIsRevealing(false)
  }, [gameState?.phase])

  useEffect(() => {
    if (roomId) {
      const unsubscribe = subscribeToRoom(roomId)
      return () => {
        unsubscribe()
      }
    }
  }, [roomId])

  // --- Components ---

  const ScoreboardModal = () => {
    if (!showScoreboard) return null

    const sortedScores = Object.entries(scores || {})
      .sort(([, a], [, b]) => b - a)

    const handleCopy = () => {
      const text = sortedScores.map(([name, score]) => `${name}: ${score}`).join('\n')
      Taro.setClipboardData({ data: text })
    }

    const handlePaste = async () => {
      try {
        const res = await Taro.getClipboardData()
        const text = res.data
        // Parse: "Name: 10"
        const newScores = {}
        text.split('\n').forEach(line => {
          const parts = line.split(/[:：]/)
          if (parts.length >= 2) {
            const name = parts[0].trim()
            const score = parseInt(parts[1].trim())
            if (!isNaN(score)) {
              newScores[name] = score
            }
          }
        })
        if (Object.keys(newScores).length > 0) {
          await importScores(roomId, newScores)
          Taro.showToast({ title: '导入成功' })
        } else {
          Taro.showToast({ title: '格式错误', icon: 'none' })
        }
      } catch (e) {
        Taro.showToast({ title: '读取剪贴板失败', icon: 'none' })
      }
    }

    return (
      <View style={{
        position: 'fixed', top: 0, left: 0, width: '100%', height: '100%',
        backgroundColor: 'rgba(0,0,0,0.7)', zIndex: 999,
        display: 'flex', alignItems: 'center', justifyContent: 'center'
      }} onClick={() => setShowScoreboard(false)}>
        <View style={{
          width: '80%', maxHeight: '70%', backgroundColor: '#1a1a1a',
          borderRadius: '16px', padding: '20px', display: 'flex', flexDirection: 'column'
        }} onClick={e => e.stopPropagation()}>
          <Text style={{ color: 'white', fontSize: '20px', fontWeight: 'bold', marginBottom: '15px', textAlign: 'center' }}>🏆 积分榜</Text>

          <ScrollView scrollY style={{ flex: 1, marginBottom: '20px' }}>
            {sortedScores.length === 0 ? (
              <Text style={{ color: '#666', textAlign: 'center', display: 'block', marginTop: '20px' }}>暂无数据</Text>
            ) : (
              sortedScores.map(([name, score], idx) => (
                <View key={name} style={{
                  display: 'flex', justifyContent: 'space-between', padding: '10px',
                  borderBottom: '1px solid #333'
                }}>
                  <Text style={{ color: idx < 3 ? '#ffd700' : 'white' }}>
                    {idx + 1}. {name}
                  </Text>
                  <Text style={{ color: '#4caf50', fontWeight: 'bold' }}>{score}</Text>
                </View>
              ))
            )}
          </ScrollView>

          <View style={{ display: 'flex', gap: '10px' }}>
            <Button onClick={handleCopy} style={{ flex: 1, fontSize: '12px', backgroundColor: '#333', color: 'white' }}>复制</Button>
            <Button onClick={handlePaste} style={{ flex: 1, fontSize: '12px', backgroundColor: '#333', color: 'white' }}>导入</Button>
          </View>
        </View>
      </View>
    )
  }

  // --- Phase Renderers ---

  const renderLobby = () => {
    const myPlayer = user && players.find(p => p.user_id === user.id)
    const isHost = players.length > 0 && user && players[0].user_id === user.id
    const allReady = players.length > 0 && players.every(p => p.is_ready)
    const is5v5 = roomMode === '5v5'
    const totalSlots = is5v5 ? 10 : 8
    const isFull = players.length >= totalSlots

    return (
      <View style={{ minHeight: '100vh', padding: '20px', backgroundColor: '#121212', display: 'flex', flexDirection: 'column' }}>

        {/* Header */}
        <View style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '20px' }}>
          <View>
            <Text style={{ fontSize: '12px', color: '#666' }}>ROOM CODE</Text>
            <Text style={{ fontSize: '32px', fontWeight: 'bold', color: 'white', letterSpacing: '2px' }}>{roomCode}</Text>
          </View>
          <View
            onClick={() => setShowScoreboard(true)}
            style={{ backgroundColor: '#333', padding: '8px 12px', borderRadius: '8px' }}
          >
            <Text style={{ color: '#ffd700', fontSize: '12px', fontWeight: 'bold' }}>🏆 积分榜</Text>
          </View>
        </View>

        {/* Grid */}
        <View style={{
          display: 'grid',
          gridTemplateColumns: is5v5 ? 'repeat(5, 1fr)' : 'repeat(4, 1fr)',
          gap: '8px',
          marginBottom: '100px'
        }}>
          {players.map(player => (
            <View key={player.id} style={{ display: 'flex', flexDirection: 'column', alignItems: 'center' }}>
              <View style={{
                width: '44px', height: '44px', borderRadius: '12px',
                backgroundColor: player.is_ready ? '#00e676' : '#333',
                display: 'flex', alignItems: 'center', justifyContent: 'center',
                marginBottom: '6px', border: player.user_id === user?.id ? '2px solid white' : 'none'
              }}>
                <Text style={{ color: player.is_ready ? '#000' : '#888', fontWeight: 'bold', fontSize: '18px' }}>
                  {player.user?.nickname?.[0] || '?'}
                </Text>
              </View>
              <Text style={{ fontSize: '10px', color: '#888', width: '100%', textAlign: 'center', overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap' }}>
                {player.user?.nickname || '未知'}
              </Text>
            </View>
          ))}
          {Array.from({ length: Math.max(0, totalSlots - players.length) }).map((_, i) => (
            <View key={i} style={{ display: 'flex', flexDirection: 'column', alignItems: 'center', opacity: 0.3 }}>
              <View style={{ width: '44px', height: '44px', borderRadius: '12px', border: '1px dashed #555', marginBottom: '6px' }} />
            </View>
          ))}
        </View>

        {/* Footer */}
        <View style={{
          position: 'fixed', bottom: 0, left: 0, width: '100%',
          padding: '20px', paddingBottom: '40px', backgroundColor: '#1e1e1e',
          borderTop: '1px solid #333', display: 'flex', flexDirection: 'column', gap: '10px'
        }}>
          {isHost && (
            <Button
              style={{ backgroundColor: '#333', color: isFull ? '#666' : 'white', fontSize: '14px', borderRadius: '8px' }}
              onClick={() => addBot(roomId)}
              disabled={isFull}
            >
              {isFull ? '房间已满' : '+ 添加机器人'}
            </Button>
          )}

          {myPlayer && (
            <Button
              style={{
                backgroundColor: myPlayer.is_ready ? '#424242' : '#2979ff',
                color: 'white', borderRadius: '8px', fontWeight: 'bold'
              }}
              onClick={() => setReady(myPlayer.id, !myPlayer.is_ready)}
            >
              {myPlayer.is_ready ? '取消准备' : '准备'}
            </Button>
          )}

          {isHost && (
            <Button
              style={{
                backgroundColor: (allReady && isFull) ? '#00e676' : '#2e3d34',
                color: (allReady && isFull) ? '#000' : '#666',
                borderRadius: '8px', fontWeight: 'bold'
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
              开始游戏
            </Button>
          )}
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
      <View style={{ minHeight: '100vh', padding: '20px', backgroundColor: '#000', display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center' }}>
        <Text style={{ color: '#888', fontSize: '14px', marginBottom: '20px' }}>CONFIDENTIAL</Text>

        <View
          onClick={() => setViewedRole(true)}
          style={{
            width: '280px', height: '400px',
            backgroundColor: viewedRole ? (myRole === 'spy' ? '#d32f2f' : '#1976d2') : '#212121',
            borderRadius: '24px', display: 'flex', flexDirection: 'column',
            alignItems: 'center', justifyContent: 'center', marginBottom: '40px',
            border: '1px solid #333', position: 'relative', overflow: 'hidden'
          }}
        >
          {viewedRole ? (
            <>
              <Text style={{ color: 'rgba(255,255,255,0.9)', fontSize: '48px', fontWeight: 'bold', marginBottom: '30px' }}>
                {myRole === 'spy' ? '内鬼' : '特工'}
              </Text>
              <View style={{ width: '80%', backgroundColor: 'rgba(0,0,0,0.3)', padding: '20px', borderRadius: '16px' }}>
                <Text style={{ color: 'white', display: 'block', marginBottom: '8px', fontWeight: 'bold' }}>TEAM {myTeam}</Text>
                <Text style={{ color: 'rgba(255,255,255,0.6)', fontSize: '12px', lineHeight: '1.5' }}>
                  队友: {teammates.map(p => p.user?.nickname).join(', ')}
                </Text>
              </View>
            </>
          ) : (
            <Text style={{ color: '#555', fontSize: '16px', letterSpacing: '2px' }}>TAP TO REVEAL</Text>
          )}
        </View>

        {viewedRole && isHost && (
          <Button
            style={{ width: '80%', backgroundColor: 'white', color: 'black', borderRadius: '30px', fontWeight: 'bold' }}
            onClick={() => nextPhase(roomId, 'discussion')}
          >
            开始对局
          </Button>
        )}
      </View>
    )
  }

  const renderDiscussion = () => {
    const isHost = players.length > 0 && players[0].user_id === user?.id

    return (
      <View style={{ minHeight: '100vh', padding: '20px', backgroundColor: '#121212', display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center' }}>
        <Text style={{ color: 'white', fontSize: '24px', fontWeight: 'bold', marginBottom: '10px' }}>比赛进行中</Text>
        <Text style={{ color: '#666', fontSize: '14px', marginBottom: '60px' }}>请在比赛结束后由房主判定胜负</Text>

        {isHost ? (
          <View style={{ width: '100%', gap: '20px', display: 'flex', flexDirection: 'column' }}>
            <Button
              style={{ backgroundColor: '#1976d2', color: 'white', padding: '20px', height: 'auto' }}
              onClick={() => setMatchResult(roomId, 'A')}
            >
              A 队获胜
            </Button>
            <Button
              style={{ backgroundColor: '#d32f2f', color: 'white', padding: '20px', height: 'auto' }}
              onClick={() => setMatchResult(roomId, 'B')}
            >
              B 队获胜
            </Button>
          </View>
        ) : (
          <Text style={{ color: '#444' }}>等待房主确认比赛结果...</Text>
        )}
      </View>
    )
  }

  const renderVoting = () => {
    const isHost = players.length > 0 && players[0].user_id === user?.id
    const myPlayer = players.find(p => p.user_id === user?.id)
    const myTeam = myPlayer?.team

    // Determine Winning Team
    const winningTeam = gameState?.match_winner
    const isWinner = myTeam === winningTeam
    const losingTeam = winningTeam === 'A' ? 'B' : 'A'

    // Only losing team members can vote, and they vote for their own team members
    const targetPlayers = players.filter(p => p.team === losingTeam)

    // Check if I have voted
    const hasVoted = votes.some(v => v.voter_id === myPlayer?.id)

    // Vote counts (for visual feedback if needed, usually hidden until reveal)
    const voteCounts = {}
    votes.forEach(v => {
      voteCounts[v.target_id] = (voteCounts[v.target_id] || 0) + 1
    })

    if (isWinner) {
      return (
        <View style={{ minHeight: '100vh', backgroundColor: '#121212', display: 'flex', alignItems: 'center', justifyContent: 'center', flexDirection: 'column' }}>
          <Text style={{ fontSize: '40px', marginBottom: '20px' }}>🎉</Text>
          <Text style={{ color: '#00e676', fontSize: '24px', fontWeight: 'bold', marginBottom: '10px' }}>胜利!</Text>
          <Text style={{ color: '#666' }}>等待败方 ({losingTeam}队) 揪出内鬼...</Text>
          {isHost && (
            <Button
              style={{ marginTop: '50px', backgroundColor: '#333', color: 'white', fontSize: '14px' }}
              onClick={async () => {
                if (isRevealing) return
                setIsRevealing(true)
                try {
                  await revealResults(roomId)
                } catch (e) {
                  setIsRevealing(false)
                  Taro.showToast({ title: '公布失败', icon: 'none' })
                }
              }}
              disabled={isRevealing}
            >
              {isRevealing ? '处理中...' : '强制公布结果 (房主)'}
            </Button>
          )}
        </View>
      )
    }

    return (
      <View style={{ minHeight: '100vh', padding: '20px', backgroundColor: '#121212' }}>
        <View style={{ marginBottom: '30px', textAlign: 'center', marginTop: '40px' }}>
          <Text style={{ fontSize: '24px', fontWeight: 'bold', display: 'block', color: '#ff5252' }}>比赛失败</Text>
          <Text style={{ color: '#888', fontSize: '14px', marginTop: '10px' }}>请找出潜伏在队伍中的内鬼</Text>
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
                  backgroundColor: isSelected ? 'rgba(211, 47, 47, 0.2)' : '#1e1e1e',
                  border: isSelected ? '2px solid #ff5252' : '2px solid transparent',
                  borderRadius: '16px', padding: '20px',
                  display: 'flex', flexDirection: 'column', alignItems: 'center',
                  opacity: hasVoted && !isSelected ? 0.5 : 1
                }}
              >
                <View style={{
                  width: '50px', height: '50px', backgroundColor: '#333', borderRadius: '25px',
                  marginBottom: '10px', display: 'flex', alignItems: 'center', justifyContent: 'center'
                }}>
                  <Text style={{ fontSize: '20px', color: '#fff' }}>{p.user?.nickname?.[0]}</Text>
                </View>
                <Text style={{ fontSize: '14px', color: '#fff' }}>{p.user?.nickname}</Text>
                {/* Show own vote marker if voted */}
                {hasVoted && isSelected && <Text style={{ color: '#ff5252', fontSize: '10px', marginTop: '5px' }}>已投</Text>}
              </View>
            )
          })}
        </View>

        <View style={{ position: 'fixed', bottom: 0, left: 0, width: '100%', padding: '20px', backgroundColor: '#1e1e1e', boxSizing: 'border-box' }}>
          {hasVoted ? (
            <Button style={{ backgroundColor: '#333', color: '#888' }} disabled>等待结果...</Button>
          ) : (
            <Button
              style={{ backgroundColor: selectedVoteId ? '#d32f2f' : '#333', color: 'white' }}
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
              style={{ marginTop: '10px', backgroundColor: 'transparent', color: '#666', border: '1px solid #333' }}
              onClick={async () => {
                if (isRevealing) return
                setIsRevealing(true)
                try {
                  await revealResults(roomId)
                } catch (e) {
                  setIsRevealing(false)
                  Taro.showToast({ title: '公布失败', icon: 'none' })
                }
              }}
              disabled={isRevealing}
            >
              {isRevealing ? '处理中...' : '公布结果 (房主)'}
            </Button>
          )}
        </View>
      </View>
    )
  }

  const renderReveal = () => {
    const isHost = players.length > 0 && players[0].user_id === user?.id
    const winningTeam = gameState?.match_winner
    const teamA = players.filter(p => p.team === 'A')
    const teamB = players.filter(p => p.team === 'B')

    const votesReceived = {}
    votes.forEach(v => {
      votesReceived[v.target_id] = (votesReceived[v.target_id] || 0) + 1
    })

    const renderPlayerRow = (p) => {
      const voteCount = votesReceived[p.id] || 0
      const isSpy = p.role === 'spy'
      const isWinner = p.team === winningTeam

      // Determine individual outcome (simplified visual, not exact calculation here)
      // We rely on Scoreboard for exact score changes, here we just show roles/votes.

      return (
        <View key={p.id} style={{ display: 'flex', justifyContent: 'space-between', padding: '12px 16px', backgroundColor: '#1e1e1e', borderRadius: '8px', marginBottom: '8px', alignItems: 'center' }}>
          <View style={{ display: 'flex', alignItems: 'center' }}>
            <Text style={{ fontSize: '14px', color: 'white', fontWeight: 'bold', marginRight: '10px' }}>{p.user?.nickname}</Text>
            {voteCount > 0 && (
              <View style={{ backgroundColor: '#d32f2f', borderRadius: '4px', padding: '2px 6px', marginLeft: '5px' }}>
                <Text style={{ color: 'white', fontSize: '10px' }}>{voteCount}票</Text>
              </View>
            )}
          </View>
          <View style={{ display: 'flex', alignItems: 'center', gap: '10px' }}>
            <Text style={{ fontSize: '12px', fontWeight: 'bold', color: isSpy ? '#ff5252' : '#2979ff' }}>
              {isSpy ? '内鬼' : '特工'}
            </Text>
          </View>
        </View>
      )
    }

    return (
      <View style={{ minHeight: '100vh', padding: '20px', backgroundColor: '#121212', paddingBottom: '100px' }}>
        <View style={{ textAlign: 'center', margin: '20px 0' }}>
          <Text style={{ color: '#ffd700', fontSize: '16px', letterSpacing: '2px' }}>WINNER</Text>
          <Text style={{ color: 'white', fontSize: '32px', fontWeight: 'bold' }}>TEAM {winningTeam}</Text>
        </View>

        {/* Scoreboard Trigger */}
        <View onClick={() => setShowScoreboard(true)} style={{ backgroundColor: '#333', padding: '10px', borderRadius: '8px', marginBottom: '30px', alignItems: 'center', display: 'flex', justifyContent: 'center' }}>
          <Text style={{ color: '#ffd700' }}>查看最新积分榜 &gt;</Text>
        </View>

        <View style={{ marginBottom: '30px' }}>
          <Text style={{ color: '#888', marginBottom: '10px', display: 'block' }}>A 队</Text>
          {teamA.map(renderPlayerRow)}
        </View>

        <View style={{ marginBottom: '30px' }}>
          <Text style={{ color: '#888', marginBottom: '10px', display: 'block' }}>B 队</Text>
          {teamB.map(renderPlayerRow)}
        </View>

        <View style={{ marginTop: '40px', display: 'flex', flexDirection: 'column', alignItems: 'center', gap: '15px' }}>
          {isHost ? (
            <Button
              style={{ width: '200px', backgroundColor: '#00e676', color: '#000', borderRadius: '25px', fontWeight: 'bold', marginBottom: '15px' }}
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
            <Button style={{ width: '220px', backgroundColor: '#333', color: '#888', borderRadius: '25px' }} disabled>
              等待房主开始下一局...
            </Button>
          )}

          <Button
            style={{ width: '150px', backgroundColor: 'transparent', color: '#666', fontSize: '14px' }}
            onClick={() => Taro.reLaunch({ url: '/pages/index/index' })}
          >
            返回首页
          </Button>
        </View>
      </View>
    )
  }

  if (!user || !gameState) return <View style={{ height: '100vh', backgroundColor: '#121212', display: 'flex', alignItems: 'center', justifyContent: 'center' }}><Text style={{ color: '#666' }}>加载中...</Text></View>

  return (
    <View style={{ backgroundColor: '#121212', minHeight: '100vh' }}>
      <ScoreboardModal />
      {gameState.phase === 'lobby' && renderLobby()}
      {gameState.phase === 'role_assignment' && renderRoleAssignment()}
      {gameState.phase === 'discussion' && renderDiscussion()}
      {gameState.phase === 'voting' && renderVoting()}
      {(gameState.phase === 'reveal' || gameState.phase === 'result') && renderReveal()}
    </View>
  )
}