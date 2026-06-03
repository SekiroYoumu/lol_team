import { View, Text, Input, Button } from '@tarojs/components'
import Taro from '@tarojs/taro'
import { useState } from 'react'
import { createRoom, joinRoom } from '../../services/room'

// Minimal inline styles to avoid external CSS dependencies for now
const styles = {
  container: {
    minHeight: '100vh',
    display: 'flex',
    flexDirection: 'column' as const,
    alignItems: 'center',
    justifyContent: 'center',
    padding: '24px',
    backgroundColor: '#121212'
  },
  header: {
    marginBottom: '40px',
    textAlign: 'center' as const
  },
  title: {
    fontSize: '48px',
    fontWeight: 'bold',
    color: '#00e676', // Neon Green
    display: 'block',
    marginBottom: '8px',
    textShadow: '0 0 10px rgba(0, 230, 118, 0.5)',
    letterSpacing: '2px'
  },
  subtitle: {
    fontSize: '16px',
    color: '#888',
    letterSpacing: '4px',
    textTransform: 'uppercase' as const
  },
  card: {
    width: '100%',
    maxWidth: '320px',
    backgroundColor: '#1e1e1e',
    borderRadius: '24px',
    boxShadow: '0 10px 30px rgba(0, 0, 0, 0.5)',
    padding: '30px',
    border: '1px solid #333'
  },
  section: {
    marginTop: '24px',
    paddingTop: '24px',
    borderTop: '1px solid #333'
  },
  label: {
    fontSize: '12px',
    fontWeight: 'bold',
    color: '#666',
    marginBottom: '10px',
    display: 'block',
    letterSpacing: '1px'
  },
  input: {
    width: '100%',
    backgroundColor: '#2d2d2d',
    border: '1px solid #444',
    borderRadius: '12px',
    padding: '12px',
    fontSize: '16px',
    color: 'white',
    boxSizing: 'border-box' as const,
    height: '50px' // Fixed height for input
  },
  buttonGroup: {
    display: 'grid',
    gridTemplateColumns: '1fr 1fr',
    gap: '16px'
  },
  btnBlue: {
    backgroundColor: '#2979ff',
    color: 'white',
    width: '100%',
    borderRadius: '12px',
    fontSize: '16px',
    margin: 0,
    fontWeight: 'bold',
    border: 'none',
    boxShadow: '0 4px 10px rgba(41, 121, 255, 0.3)'
  },
  btnIndigo: {
    backgroundColor: '#d32f2f',
    color: 'white',
    width: '100%',
    borderRadius: '12px',
    fontSize: '16px',
    margin: 0,
    fontWeight: 'bold',
    border: 'none',
    boxShadow: '0 4px 10px rgba(211, 47, 47, 0.3)'
  },
  btnGreen: {
    backgroundColor: '#00e676',
    color: '#000',
    width: '80px',
    borderRadius: '12px',
    fontSize: '16px',
    margin: 0,
    padding: 0,
    display: 'flex',
    alignItems: 'center',
    justifyContent: 'center',
    fontWeight: 'bold',
    boxShadow: '0 4px 10px rgba(0, 230, 118, 0.3)'
  },
  joinRow: {
    display: 'flex',
    gap: '10px'
  }
}

export default function Index() {
  const [nickname, setNickname] = useState('')
  const [roomCode, setRoomCode] = useState('')
  const [loading, setLoading] = useState(false)

  const handleCreate = async (mode: '4v4' | '5v5') => {
    if (!nickname) {
      Taro.showToast({ title: '请输入昵称', icon: 'none' })
      return
    }
    setLoading(true)
    try {
      const { roomId } = await createRoom(mode, nickname)
      Taro.navigateTo({ url: `/pages/room/index?roomId=${roomId}` })
    } catch (error) {
      console.error(error)
      Taro.showToast({ title: '创建失败: ' + (error as Error).message, icon: 'none' })
    } finally {
      setLoading(false)
    }
  }

  const handleJoin = async () => {
    if (!nickname || !roomCode) {
      Taro.showToast({ title: '请输入昵称和房间码', icon: 'none' })
      return
    }
    setLoading(true)
    try {
      const { roomId } = await joinRoom(roomCode, nickname)
      Taro.navigateTo({ url: `/pages/room/index?roomId=${roomId}` })
    } catch (error) {
      console.error(error)
      Taro.showToast({ title: '加入失败: ' + (error as Error).message, icon: 'none' })
    } finally {
      setLoading(false)
    }
  }

  return (
    <View style={styles.container}>
      <View style={styles.header}>
        <Text style={styles.title}>谁是内鬼</Text>
        <Text style={styles.subtitle}>大乱斗，启动！</Text>
      </View>

      <View style={styles.card}>
        <View>
          <Text style={styles.label}>你的昵称</Text>
          <Input
            style={styles.input}
            placeholder='请输入昵称'
            placeholderStyle='color: #666'
            value={nickname}
            onInput={(e) => setNickname(e.detail.value)}
          />
        </View>

        <View style={styles.section}>
          <Text style={styles.label}>创建房间</Text>
          <View style={styles.buttonGroup}>
            <Button
              style={styles.btnBlue}
              onClick={() => handleCreate('4v4')}
              disabled={loading}
            >
              4 v 4
            </Button>
            <Button
              style={styles.btnIndigo}
              onClick={() => handleCreate('5v5')}
              disabled={loading}
            >
              5 v 5
            </Button>
          </View>
        </View>

        <View style={styles.section}>
          <Text style={styles.label}>加入房间</Text>
          <View style={styles.joinRow}>
            <Input
              style={{ ...styles.input, flex: 1 }}
              placeholder='房间码'
              placeholderStyle='color: #666'
              type='number'
              value={roomCode}
              onInput={(e) => setRoomCode(e.detail.value)}
            />
            <Button
              style={styles.btnGreen}
              onClick={handleJoin}
              disabled={loading}
            >
              加入
            </Button>
          </View>
        </View>
      </View>
    </View>
  )
}
