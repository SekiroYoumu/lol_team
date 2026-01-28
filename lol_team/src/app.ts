
import { PropsWithChildren } from 'react'
import Taro, { useLaunch } from '@tarojs/taro'
import './app.scss'

function App({ children }: PropsWithChildren<any>) {
  useLaunch(() => {
    if (!Taro.cloud) {
      console.error('请使用 2.2.3 或以上的基础库以使用云能力')
    } else {
      Taro.cloud.init({
        env: 'cloud1-4gn5qdbf68158212', // Updated environment ID
        traceUser: true,
      })
    }
    console.log('App launched.')
  })

  return children
}

export default App