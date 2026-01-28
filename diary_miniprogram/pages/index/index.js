// index.js
Page({
  data: {
    diaryContent: ''
  },
  
  onLoad: function() {
    // 页面加载时执行
  },
  
  // 输入框内容变化时触发
  onInputChange: function(e) {
    this.setData({
      diaryContent: e.detail.value
    });
  },
  
  // 提交日记内容
  submitDiary: function() {
    if (!this.data.diaryContent.trim()) {
      wx.showToast({
        title: '请输入日记内容',
        icon: 'none'
      });
      return;
    }
    
    wx.showLoading({
      title: '正在分析...',
    });
    
    // 调用后端API
    wx.request({
      url: 'http://127.0.0.1:5000/api/process',
      method: 'POST',
      data: {
        diary_content: this.data.diaryContent
      },
      success: (res) => {
        wx.hideLoading();
        if (res.statusCode === 200) {
          // 将结果存储到全局数据
          const app = getApp();
          app.globalData.analysisResult = res.data;
          
          // 跳转到结果页面
          wx.navigateTo({
            url: '/pages/diary/diary'
          });
        } else {
          wx.showToast({
            title: '处理失败，请重试',
            icon: 'none'
          });
        }
      },
      fail: () => {
        wx.hideLoading();
        wx.showToast({
          title: '网络错误，请重试',
          icon: 'none'
        });
      }
    });
  }
})