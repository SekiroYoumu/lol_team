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
    backgroundColor: '#f3f4f6'
  },
  header: {
    marginBottom: '40px',
    textAlign: 'center' as const
  },
  title: {
    fontSize: '36px',
    fontWeight: 'bold',
    color: '#2563eb',
    display: 'block',
    marginBottom: '8px'
  },
  subtitle: {
    fontSize: '14px',
    color: '#6b7280'
  },
  card: {
    width: '100%',
    maxWidth: '320px',
    backgroundColor: 'white',
    borderRadius: '12px',
    boxShadow: '0 4px 6px -1px rgba(0, 0, 0, 0.1)',
    padding: '24px'
  },
  section: {
    marginTop: '16px',
    paddingTop: '16px',
    borderTop: '1px solid #f3f4f6'
  },
  label: {
    fontSize: '14px',
    fontWeight: 500,
    color: '#374151',
    marginBottom: '8px',
    display: 'block'
  },
  input: {
    width: '100%',
    backgroundColor: '#f9fafb',
    border: '1px solid #e5e7eb',
    borderRadius: '8px',
    padding: '12px',
    fontSize: '16px',
    boxSizing: 'border-box' as const,
    height: '48px' // Fixed height for input
  },
  buttonGroup: {
    display: 'grid',
    gridTemplateColumns: '1fr 1fr',
    gap: '16px'
  },
  btnBlue: {
    backgroundColor: '#2563eb',
    color: 'white',
    width: '100%',
    borderRadius: '8px',
    fontSize: '16px',
    margin: 0
  },
  btnIndigo: {
    backgroundColor: '#4f46e5',
    color: 'white',
    width: '100%',
    borderRadius: '8px',
    fontSize: '16px',
    margin: 0
  },
  btnGreen: {
    backgroundColor: '#22c55e',
    color: 'white',
    width: '80px',
    borderRadius: '8px',
    fontSize: '16px',
    margin: 0,
    padding: 0,
    display: 'flex',
    alignItems: 'center',
    justifyContent: 'center'
  },
  joinRow: {
    display: 'flex',
    gap: '8px'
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
