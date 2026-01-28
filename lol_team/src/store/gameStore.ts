import { create } from 'zustand'

export interface User {
  id: string
  nickname: string
  avatar_url: string
}

export interface Player {
  id: string
  room_id: string
  user_id: string
  role: 'good' | 'spy' | 'none'
  team?: 'A' | 'B'
  is_ready: boolean
  has_viewed_role: boolean
  user?: User
}

export interface Vote {
  id: string
  room_id: string
  voter_id: string
  target_id: string
  created_at: any
}

export interface GameState {
  id: string
  room_id: string
  phase: 'lobby' | 'role_assignment' | 'discussion' | 'voting' | 'reveal' | 'result'
  timer_seconds: number
  is_active: boolean
}

export interface RoomInfo {
  id: string
  mode: '4v4' | '5v5'
  room_code: string
}

interface GameStore {
  user: User | null
  roomCode: string | null
  roomId: string | null
  roomMode: '4v4' | '5v5' | null // Add roomMode
  players: Player[]
  votes: Vote[]
  gameState: GameState | null
  myRole: 'good' | 'spy' | 'none' | null

  setUser: (user: User) => void
  setRoom: (roomId: string, roomCode: string, mode?: '4v4' | '5v5') => void
  setPlayers: (players: Player[]) => void
  setVotes: (votes: Vote[]) => void
  setGameState: (gameState: GameState) => void
  setMyRole: (role: 'good' | 'spy' | 'none') => void
  resetGame: () => void
}

export const useGameStore = create<GameStore>((set) => ({
  user: null,
  roomCode: null,
  roomId: null,
  roomMode: null,
  players: [],
  votes: [],
  gameState: null,
  myRole: null,

  setUser: (user) => set({ user }),
  setRoom: (roomId, roomCode, mode) => set({ roomId, roomCode, roomMode: mode || null }),
  setPlayers: (players) => set({ players }),
  setVotes: (votes) => set({ votes }),
  setGameState: (gameState) => set({ gameState }),
  setMyRole: (role) => set({ myRole: role }),
  resetGame: () => set({
    roomCode: null,
    roomId: null,
    roomMode: null,
    players: [],
    votes: [],
    gameState: null,
    myRole: null
  })
}))
