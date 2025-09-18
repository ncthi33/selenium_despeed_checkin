
import argparse
from selenium.webdriver.common.by import By

from browser_automation import BrowserManager, Node
from utils import Utility

PROJECT_URL = "https://app.despeed.net/quests"

class Setup:
    def __init__(self, node: Node, profile) -> None:
        self.node = node
        self.profile = profile
        
    def _run(self):
        self.node.go_to(f'https://app.despeed.net/register?ref=bhnKxAhzUxmB', method="get")
        Utility.wait_time(10)

class Auto:
    def __init__(self, node: Node, profile: dict) -> None:
        self.driver = node._driver
        self.node = node
        self.profile_name = profile.get('profile_name')
        self.email = profile.get('email')
        self.pwd_email = profile.get('pwd_email')

    def is_login(self):
        user_element = self.node.find(By.XPATH, '//div[contains(@class, "user-profile")]')
        if user_element:
            user_name = self.node.get_text(By.XPATH, './h5', user_element)
            self.node.log(f'Đã login với user: {user_name}')
            return True
        else:
            self.node.log(f'Chưa login, comfirm login')
        return False

    def login(self):
        check_login = self.is_login()
        if check_login == False:
            Utility.wait_time(10)
            return self.is_login()
        elif check_login == True:
            return check_login

    def check_in(self):
        element = self.node.find(By.XPATH, '//div[contains(@class,"left-side-contents")]')
        btns = self.node.find_all(By.XPATH, './/button[contains(@class,"d-flex align-items-center gap-2")]', element)
        if btns:
            for btn in btns:
                self.node.click(btn)
            return True
        else: return False 

    def _run(self):
        self.node.new_tab(f'{PROJECT_URL}', method="get")
        if not self.login():
            self.node.snapshot(f'Login thất bại')
        div_point = self.node.find(By.XPATH, '//div[contains(@class,"quest-card gradient d-flex gap-3")]')
        point_ = self.node.get_text(By.XPATH, './/h3', div_point)
        if not self.check_in():
            self.node.snapshot(f'Check-in thất bại')
        point = self.node.get_text(By.XPATH, './/h3', div_point)
        plus = float(point)- float(point_)
        self.node.snapshot(f'Check-in thành công. Point: {point}. + {plus}')

if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--auto', action='store_true', help="Chạy ở chế độ tự động")
    parser.add_argument('--headless', action='store_true', help="Chạy trình duyệt ẩn")
    parser.add_argument('--disable-gpu', action='store_true', help="Tắt GPU")
    args = parser.parse_args()

    profiles = Utility.read_data('profile_name', 'email', 'pwd_email')
    max_profiles = Utility.read_config('MAX_PROFLIES')
    max_profiles = int(max_profiles[0]) if max_profiles else 4
    
    if not profiles:
        print("Không có dữ liệu để chạy")
        exit()

    browser_manager = BrowserManager(AutoHandlerClass=Auto, SetupHandlerClass=Setup)
    # browser_manager.config_extension('Meta-Wallet-*.crx','OKX-Wallet-*.crx')
    browser_manager.run_terminal(
        profiles=profiles,
        max_concurrent_profiles=max_profiles,
        auto=args.auto,
        headless=args.headless,
        disable_gpu=args.disable_gpu,
    )