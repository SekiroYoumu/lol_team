export default defineAppConfig({
  pages: [
    'pages/index/index',
    'pages/room/index'
  ],
  window: {
    backgroundTextStyle: 'light',
    navigationBarBackgroundColor: '#fff',
    navigationBarTitleText: '谁是内鬼',
    navigationBarTextStyle: 'black'
  },
  style: 'v2',
  lazyCodeLoading: 'requiredComponents'
})
