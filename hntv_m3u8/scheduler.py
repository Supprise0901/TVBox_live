import os
import sys
import schedule as schedule
import subprocess
import threading
import time
from datetime import datetime, timedelta
from origin.run_main_scheduler_live_origin import job_origin_main_test


# 运行 main.py 脚本
def run_download_hntv():
    try:
        # 获取当前 Python 可执行路径
        python_executable = sys.executable
        print("Running run_get_henan_channel.py...")
        subprocess.run([python_executable, "run_get_henan_channel.py"], check=True)
        print("\nrun_get_henan_channel.py executed successfully.\n")
        return True
    except subprocess.CalledProcessError as e:
        print(f"Error running run_get_henan_channel.py: {e}")
        return False


def run_main_test():
    try:
        # 获取当前 Python 可执行路径
        python_executable = sys.executable
        print("Running run_main_test.py...")
        subprocess.run([python_executable, "run_main_test.py"], check=True)
        print("\nrun_main_test.py executed successfully.\n")
        return True
    except subprocess.CalledProcessError as e:
        print(f"Error running run_main_test.py: {e}")
        return False


def run_ffmpeg_test():
    try:
        # 获取当前 Python 可执行路径
        python_executable = sys.executable
        print("Running run_ffmpeg_test.py...")
        subprocess.run([python_executable, "run_ffmpeg_test.py"], check=True)
        print("\nrun_ffmpeg_test.py executed successfully.\n")
        return True
    except subprocess.CalledProcessError as e:
        print(f"Error running run_ffmpeg_test.py: {e}")
        return False


# 运行 run.bat 脚本
# 定义运行 Git 命令的函数
def push_github():
    # 执行 Windows 下的 up.dat 文件
    subprocess.run('D:\\pyproject\\TVBox_live\\run_push.bat', shell=True)


def job_run_download_hntv():
    start_time = time.time()
    print(f'\n在{datetime.now().strftime("%Y-%m-%d %H:%M:%S")}开始执行\n')
    if run_download_hntv():
        push_github()
        print(f'\n在{datetime.now().strftime("%Y-%m-%d %H:%M:%S")}执行结束')
    end_time = time.time()
    execution_time = end_time - start_time
    print(f"收集节点共耗时: {execution_time:.2f} 秒\n")


def job_run_main_test():
    start_time = time.time()
    print(f'\n在{datetime.now().strftime("%Y-%m-%d %H:%M:%S")}开始执行\n')
    if run_main_test():
        # push_github()
        print(f'\n在{datetime.now().strftime("%Y-%m-%d %H:%M:%S")}执行结束')
    end_time = time.time()
    execution_time = end_time - start_time
    print(f"收集节点共耗时: {execution_time / 60:.1f} 分\n")


def job_run_ffmpeg_test():
    start_time = time.time()
    print(f'\n在{datetime.now().strftime("%Y-%m-%d %H:%M:%S")}开始执行\n')
    if run_ffmpeg_test():
        # push_github()
        print(f'\n在{datetime.now().strftime("%Y-%m-%d %H:%M:%S")}执行结束')
    end_time = time.time()
    execution_time = end_time - start_time
    print(f"收集节点共耗时: {execution_time / 60:.1f} 分\n")


def job_get_live_info():
    """
    使用文件目录Single_live_txt中的Single_live_txt.py下载获取sing_live_txt目录中url的直播源
    """
    # 获取当前脚本的绝对路径
    current_dir = os.path.dirname(os.path.abspath(__file__))

    # 计算get_live_info.py的绝对路径（向上退一级再到single_live_txt）
    parent_dir = os.path.dirname(current_dir)  # 获取父目录(TVBox_live)
    get_live_info_path = os.path.join(parent_dir, "single_live_txt", "Single_live_txt.py")

    # 确保路径使用正确的分隔符（Windows）
    get_live_info_path = os.path.normpath(get_live_info_path)

    print(f"Looking for script at: {get_live_info_path}")  # 调试信息

    # 检查文件是否存在
    if not os.path.exists(get_live_info_path):
        print(f"Error: File not found at {get_live_info_path}")
        return

    # 切换到get_live_info.py所在目录
    original_cwd = os.getcwd()
    target_dir = os.path.dirname(get_live_info_path)
    os.chdir(target_dir)

    try:
        # 使用绝对路径运行脚本
        subprocess.run([sys.executable, get_live_info_path], check=True)
        # 推送github
        # push_github()
        print("Successfully executed get_live_info.py")
    except subprocess.CalledProcessError as e:
        print(f"Error running get_live_info.py: {e}")
    finally:
        os.chdir(original_cwd)  # 恢复原工作目录


def app_restart():
    # 执行 Windows 下的 up.dat 文件
    subprocess.run('D:\\pyproject\\TVBox_live\\App_restart.bat', shell=True)


if __name__ == '__main__':
    job_run_download_hntv()
    # job_run_ffmpeg_test()
    # job_run_main_test()
    # job_origin_main_test()
    job_get_live_info()
    app_restart()

    # 定义 request_main 时间点和对应的任务 暂时废弃
    # tasks_job_run_main_test = [
    #     ("05:05", job_run_main_test),
    # ("11:05", job_run_main_test),
    # ("16:30", job_run_main_test),
    # ("18:05", job_run_main_test),
    # ("20:05", job_run_main_test),
    # ("21:05", job_run_main_test),
    # ]
    # 定义origin目录中run_main的直播源初筛每周执行一次
    # tasks_job_origin_main_test = [
    #     # ("06:10", job_origin_main_test),
    #     # ("11:10", job_origin_main_test),
    #     # ("17:00", job_origin_main_test),
    #     ("22:05", job_origin_main_test),
    # ]
    #

    # 定义全局状态变量，用于标记 origin 任务是否正在运行 以下代码的主要作用是防止7天初筛与每天测试ffmpeg运行产生互斥
    origin_running = False


    # 包装 ffmpeg 测试任务
    def job_run_ffmpeg_test_wrapper():
        # 如果 origin 任务正在运行，则跳过 ffmpeg 测试
        if origin_running:
            print("跳过: ffmpeg 测试任务（当前正在执行 origin 任务）")
        else:
            job_run_ffmpeg_test()


    # 注意这里使用包装后的 ffmpeg 测试函数，精筛目录hntv_m3u8/origin/live_origin.txt中可播放直播源
    tasks_job_run_ffmpeg_test = [
        ("05:05", job_run_ffmpeg_test_wrapper),
    ]


    # 包装 origin 任务，执行前后设置全局变量
    def job_origin_main_test_wrapper():
        global origin_running
        origin_running = True
        try:
            job_origin_main_test()
        finally:
            origin_running = False


    # 使用包装后的 origin 任务函数，初筛获取url订阅直播源，保存到\hntv_m3u8\origin\origin\live_origin.txt
    tasks_job_origin_main_test = [
        ("22:55", job_origin_main_test_wrapper),
    ]


    # 注册任务
    # 通用线程执行器
    def run_in_thread(job_func):
        job_thread = threading.Thread(target=job_func)
        job_thread.daemon = True  # 后台线程，程序退出时自动结束
        job_thread.start()


    def register_tasks():
        # 注册 ffmpeg 测试任务
        for time_str, task_func in tasks_job_run_ffmpeg_test:
            schedule.every().day.at(time_str).do(lambda func=task_func: run_in_thread(func))

        # 河南地方频道任务（奇数小时 +02 分）
        for hour in range(0, 24, 1):
            schedule.every().day.at(f"{hour:02d}:05").do(lambda: run_in_thread(job_run_download_hntv))
            # +06分执行 app_restart
            # schedule.every().day.at(f"{hour:02d}:06").do(lambda: run_in_thread(app_restart))

        # 咪咕任务和重启任务（偶数小时）
        for hour in range(0, 24, 2):
            # +01分执行 job_get_live_info
            schedule.every().day.at(f"{hour:02d}:03").do(lambda: run_in_thread(job_get_live_info))
            # +05分执行 app_restart 宿舍直播业务重启服务
            schedule.every().day.at(f"{hour:02d}:01").do(lambda: run_in_thread(app_restart))

        # origin 任务,保存到\hntv_m3u8\origin\origin\live_origin.txt
        weekdays = ['monday', 'tuesday', 'wednesday', 'thursday', 'friday', 'saturday', 'sunday']
        for time_str, task_func in tasks_job_origin_main_test:
            for day in weekdays:
                getattr(schedule.every(), day).at(time_str).do(lambda func=task_func: run_in_thread(func))


    register_tasks()

    # 保持调度器运行
    while True:
        schedule.run_pending()  # 检查是否有需要运行的任务
        time.sleep(1)  # 休眠1秒钟，防止占用过多 CPU 资源
