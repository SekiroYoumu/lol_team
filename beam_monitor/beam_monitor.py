import requests
from bs4 import BeautifulSoup
import time
import re
import threading
import sys
from playsound import playsound
import os

def get_current_value():
    """
    从网站获取Current值
    """
    try:
        url = "https://status.ssrf.ac.cn/ssrf/beam/"
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        }
        response = requests.get(url, headers=headers, timeout=10)
        response.raise_for_status()
        
        soup = BeautifulSoup(response.text, 'html.parser')
        
        # 查找包含Current的文本
        # 根据网站结构，Current值可能在某个特定的HTML元素中
        # 这里使用正则表达式来查找包含"Current:"的文本
        page_text = soup.get_text()
        
        # 使用正则表达式提取Current值
        match = re.search(r'Current:\s*([0-9.]+)\s*mA', page_text)
        if match:
            current_value = float(match.group(1))
            return current_value
        else:
            print("无法找到Current值")
            return None
    except Exception as e:
        print(f"获取Current值时出错: {e}")
        return None

def play_alarm_loop():
    """
    循环播放提醒铃声，直到用户输入任意字符
    """
    print("\n警告: Current值超过阈值! 按任意键停止提醒...")
    
    # 获取声音文件路径
    sound_file = None
    windows_sound = os.path.join(os.environ.get('SystemRoot', 'C:\\Windows'), 'Media', 'Alarm01.wav')
    if os.path.exists(windows_sound):
        sound_file = windows_sound
    else:
        alternative_sound = os.path.join(os.environ.get('SystemRoot', 'C:\\Windows'), 'Media', 'notify.wav')
        if os.path.exists(alternative_sound):
            sound_file = alternative_sound
    
    # 创建一个标志来控制循环
    stop_alarm = threading.Event()
    
    def play_sound():
        """
        在单独的线程中循环播放声音
        """
        while not stop_alarm.is_set():
            try:
                if sound_file:
                    playsound(sound_file)
                else:
                    # 如果没有声音文件，使用系统提示音
                    print("\a")
                    time.sleep(1)  # 系统提示音很短，添加延迟
            except Exception as e:
                print(f"播放声音时出错: {e}")
                time.sleep(1)  # 出错时等待一段时间再试
    
    # 启动声音播放线程
    sound_thread = threading.Thread(target=play_sound)
    sound_thread.daemon = True
    sound_thread.start()
    
    try:
        # 等待用户输入
        input()
        stop_alarm.set()
        print("提醒已停止")
    except KeyboardInterrupt:
        stop_alarm.set()
        print("\n提醒已停止")
    except Exception as e:
        stop_alarm.set()
        print(f"等待用户输入时出错: {e}")

def play_alarm():
    """
    播放提醒铃声（单次）
    """
    try:
        # 尝试使用系统默认声音
        print("\a")  # 系统提示音
        
        # 尝试使用Windows系统内置的声音
        try:
            # Windows系统声音文件路径
            windows_sound = os.path.join(os.environ.get('SystemRoot', 'C:\\Windows'), 'Media', 'Alarm01.wav')
            if os.path.exists(windows_sound):
                playsound(windows_sound)
            else:
                # 如果找不到系统声音，尝试其他常见路径
                alternative_sound = os.path.join(os.environ.get('SystemRoot', 'C:\\Windows'), 'Media', 'notify.wav')
                if os.path.exists(alternative_sound):
                    playsound(alternative_sound)
                else:
                    print("找不到系统声音文件，仅使用系统提示音")
        except Exception as sound_error:
            print(f"播放系统声音时出错: {sound_error}，仅使用系统提示音")
            
        # 如果有自定义音频文件，可以使用playsound播放
        # alarm_file = "alarm.mp3"  # 替换为你的音频文件路径
        # if os.path.exists(alarm_file):
        #     playsound(alarm_file)
    except Exception as e:
        print(f"播放提醒铃声时出错: {e}")

def monitor_beam_current(threshold=180, interval=60, duration_threshold=600):
    """
    监控束流Current值，当电流稳定在阈值以上持续指定时间后播放提醒
    
    参数:
        threshold: 阈值(mA)，默认为180
        interval: 检查间隔(秒)，默认为60秒
        duration_threshold: 持续时间阈值(秒)，默认为600秒(10分钟)
    """
    print(f"开始监控束流Current值，阈值: {threshold}mA，检查间隔: {interval}秒")
    print(f"当电流稳定在{threshold}mA以上持续{duration_threshold//60}分钟后将触发报警")
    print("按Ctrl+C停止监控")
    
    # 跟踪电流超过阈值的时间
    above_threshold_start_time = None
    last_above_threshold = False
    
    try:
        while True:
            current_value = get_current_value()
            
            if current_value is not None:
                print(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] Current值: {current_value}mA")
                
                if current_value > threshold:
                    # 如果电流超过阈值
                    if not last_above_threshold:
                        # 如果之前没有超过阈值，记录开始时间
                        above_threshold_start_time = time.time()
                        print(f"电流超过阈值({threshold}mA)，开始计时...")
                    else:
                        # 如果之前已经超过阈值，计算持续时间
                        duration = time.time() - above_threshold_start_time
                        remaining_time = duration_threshold - duration
                        if remaining_time > 0:
                            print(f"电流持续超过阈值，剩余{remaining_time//60}分{int(remaining_time%60)}秒触发报警")
                        else:
                            # 如果持续时间超过阈值，触发报警
                            print(f"警告: 电流稳定在{threshold}mA以上已超过{duration_threshold//60}分钟!")
                            play_alarm_loop()
                            # 报警后重置计时
                            above_threshold_start_time = time.time()
                    
                    last_above_threshold = True
                else:
                    # 如果电流低于阈值，重置状态
                    if last_above_threshold:
                        print(f"电流降至阈值({threshold}mA)以下，重置计时")
                    above_threshold_start_time = None
                    last_above_threshold = False
            else:
                print(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] 无法获取Current值")
                # 获取失败时重置状态
                above_threshold_start_time = None
                last_above_threshold = False
            
            time.sleep(interval)
    except KeyboardInterrupt:
        print("\n监控已停止")

if __name__ == "__main__":
    # 可以通过命令行参数设置阈值、检查间隔和持续时间阈值
    threshold = 170  # 默认阈值170mA
    interval = 60  # 默认每分钟检查一次
    duration_threshold = 600  # 默认持续5分钟
    
    if len(sys.argv) > 1:
        try:
            threshold = float(sys.argv[1])
        except ValueError:
            print("阈值必须是数字")
            sys.exit(1)
    
    if len(sys.argv) > 2:
        try:
            interval = int(sys.argv[2])
        except ValueError:
            print("检查间隔必须是整数")
            sys.exit(1)
    
    if len(sys.argv) > 3:
        try:
            duration_threshold = int(sys.argv[3])
        except ValueError:
            print("持续时间阈值必须是整数(秒)")
            sys.exit(1)
    
    monitor_beam_current(threshold, interval, duration_threshold)