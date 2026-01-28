import sys
import time
sys.path.append('d:\\python')
from beam_monitor import play_alarm_loop

# 模拟Current值超过阈值的情况
print("测试: 模拟Current值超过阈值的情况")
print("即将播放循环提醒声音...")
time.sleep(2)

# 调用循环提醒函数
play_alarm_loop()

print("测试完成")