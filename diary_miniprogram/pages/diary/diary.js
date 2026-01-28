// diary.js
Page({
  data: {
    reflectionSummary: '',
    planSummary: '',
    gridData: []
  },
  
  onLoad: function() {
    // 获取全局数据
    const app = getApp();
    const result = app.globalData.analysisResult || {};
    
    this.setData({
      reflectionSummary: result.reflection_summary || '无法获取今日复盘',
      planSummary: result.plan_summary || '无法获取明日计划',
      gridData: result.grid_data || Array(9).fill('')
    });
  },
  
  // 返回首页
  goBack: function() {
    wx.navigateBack();
  },
  
  // 保存为图片
  saveAsImage: function() {
    wx.showLoading({
      title: '正在生成图片...',
    });
    
    // 创建画布
    const query = wx.createSelectorQuery();
    query.select('#diary-canvas').fields({
      node: true,
      size: true
    }).exec((res) => {
      const canvas = res[0].node;
      const ctx = canvas.getContext('2d');
      
      // 设置画布大小
      const dpr = wx.getSystemInfoSync().pixelRatio;
      canvas.width = res[0].width * dpr;
      canvas.height = res[0].height * dpr;
      ctx.scale(dpr, dpr);
      
      // 绘制背景
      ctx.fillStyle = '#ffffff';
      ctx.fillRect(0, 0, canvas.width, canvas.height);
      
      // 绘制标题
      ctx.fillStyle = '#333333';
      ctx.font = 'bold 20px sans-serif';
      ctx.textAlign = 'center';
      ctx.fillText('日记分析', canvas.width / (2 * dpr), 30);
      
      // 绘制今日复盘
      ctx.font = '16px sans-serif';
      ctx.textAlign = 'left';
      ctx.fillText('今日复盘:', 20, 60);
      
      // 绘制复盘内容（简单处理，实际应考虑文字换行）
      ctx.font = '14px sans-serif';
      ctx.fillText(this.data.reflectionSummary, 20, 80);
      
      // 绘制九宫格
      const gridSize = 80;
      const startX = (canvas.width / dpr - gridSize * 3) / 2;
      const startY = 120;
      
      // 绘制格子
      for (let i = 0; i < 3; i++) {
        for (let j = 0; j < 3; j++) {
          const x = startX + j * gridSize;
          const y = startY + i * gridSize;
          
          // 绘制边框
          ctx.strokeStyle = '#000000';
          ctx.strokeRect(x, y, gridSize, gridSize);
          
          // 绘制内容
          const index = i * 3 + j;
          ctx.font = '12px sans-serif';
          ctx.fillText(this.data.gridData[index] || '', x + 5, y + 20, gridSize - 10);
        }
      }
      
      // 绘制明日计划
      ctx.font = '16px sans-serif';
      ctx.fillText('明日计划:', 20, startY + gridSize * 3 + 30);
      
      // 绘制计划内容（简单处理，实际应考虑文字换行）
      ctx.font = '14px sans-serif';
      ctx.fillText(this.data.planSummary, 20, startY + gridSize * 3 + 50);
      
      // 导出图片
      wx.canvasToTempFilePath({
        canvas: canvas,
        success: (res) => {
          wx.hideLoading();
          
          // 保存图片到相册
          wx.saveImageToPhotosAlbum({
            filePath: res.tempFilePath,
            success: () => {
              wx.showToast({
                title: '保存成功',
                icon: 'success'
              });
            },
            fail: () => {
              wx.showToast({
                title: '保存失败',
                icon: 'none'
              });
            }
          });
        },
        fail: () => {
          wx.hideLoading();
          wx.showToast({
            title: '生成图片失败',
            icon: 'none'
          });
        }
      });
    });
  }
})