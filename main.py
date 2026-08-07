from kivy.app import App
from kivy.uix.screenmanager import ScreenManager, Screen, FadeTransition
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.clock import Clock
from kivy.graphics import Color, Rectangle, RoundedRectangle
from kivy.core.audio import SoundLoader
from kivy.animation import Animation
import requests
import time

CLR_BG = (0.07, 0.07, 0.12, 1)
CLR_CARD = (0.12, 0.12, 0.2, 1)
CLR_ACCENT = (0.2, 0.6, 1, 1)
CLR_SAFE = (0.1, 0.8, 0.4, 1)
CLR_WARN = (1, 0.6, 0, 1)
CLR_DANGER = (1, 0.2, 0.3, 1)

class ModernButton(Button):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.background_normal = ''
        self.background_color = (0, 0, 0, 0)
        self.font_size = '18sp'
        self.bold = True
        with self.canvas.before:
            self.bg_color = Color(*CLR_ACCENT)
            self.rect = RoundedRectangle(pos=self.pos, size=self.size, radius=[15])
        self.bind(pos=self.update_rect, size=self.update_rect)

    def update_rect(self, *args):
        self.rect.pos = self.pos
        self.rect.size = self.size

class WelcomeScreen(Screen):
    def __init__(self, **kw):
        super().__init__(**kw)
        layout = BoxLayout(orientation='vertical', padding=50)
        with self.canvas.before:
            Color(*CLR_BG)
            self.bg = Rectangle(size=self.size, pos=self.pos)
        self.bind(size=self.update_bg, pos=self.update_bg)

        self.logo_label = Label(text="[b]WELCOME[/b]", markup=True, font_size='60sp', color=CLR_ACCENT, opacity=0)
        self.instruction = Label(text="System Initializing...", font_size='14sp', color=(0.5, 0.5, 0.6, 1), opacity=0)

        layout.add_widget(Label())
        layout.add_widget(self.logo_label)
        layout.add_widget(self.instruction)
        layout.add_widget(Label())
        self.add_widget(layout)

    def update_bg(self, *args):
        self.bg.size = self.size
        self.bg.pos = self.pos

    def on_enter(self):
        anim = Animation(opacity=1, duration=1.5) + Animation(opacity=1, duration=1.0)
        anim.bind(on_complete=self.go_to_home)
        anim.start(self.logo_label)
        Animation(opacity=1, duration=2).start(self.instruction)

    def go_to_home(self, *args):
        self.manager.current = 'home'

class DriverApp(App):
    def build(self):
        self.monitoring = False
        self.alarm_playing = False
        self.sound = SoundLoader.load("alarm.wav")
        self.sm = ScreenManager(transition=FadeTransition())
        
        self.sm.add_widget(WelcomeScreen(name='welcome'))
        self.home_screen = Screen(name='home')
        self.monitor_screen = Screen(name='monitor')
        
        self.setup_home_ui()
        self.sm.add_widget(self.home_screen)
        self.sm.add_widget(self.monitor_screen)
        
        return self.sm

    def setup_home_ui(self):
        layout = BoxLayout(orientation='vertical', padding=[40, 180, 40, 80], spacing=20)
        with self.home_screen.canvas.before:
            Color(*CLR_BG)
            self.home_rect = Rectangle(size=self.home_screen.size)
        self.home_screen.bind(size=self.update_home_rect)

        title_box = BoxLayout(orientation='vertical', spacing=10, size_hint_y=None, height='150dp')
        title = Label(text="DRIVER SAFETY", font_size='40sp', bold=True, color=CLR_ACCENT)
        subtitle = Label(text="REAL-TIME MONITORING", font_size='18sp', color=(0.6, 0.6, 0.7, 1))
        title_box.add_widget(title)
        title_box.add_widget(subtitle)

        start_btn = ModernButton(text="START SYSTEM", size_hint=(0.9, None), height='70dp', pos_hint={'center_x': 0.5})
        start_btn.bind(on_press=self.start_monitoring)

        layout.add_widget(title_box)
        layout.add_widget(Label())
        layout.add_widget(start_btn)
        self.home_screen.add_widget(layout)

    def update_home_rect(self, instance, value):
        self.home_rect.size = instance.size

    def start_monitoring(self, instance):
        self.monitoring = True
        try: requests.get("http://10.137.111.177:5000/start", timeout=0.5)
        except: pass
        self.setup_monitor_ui()
        self.sm.current = 'monitor'
        Clock.schedule_interval(self.get_data, 0.5)

    def setup_monitor_ui(self):
        self.monitor_screen.clear_widgets()
        main_view = BoxLayout(orientation='vertical', padding=30, spacing=25)
        with self.monitor_screen.canvas.before:
            Color(*CLR_BG); Rectangle(size=(2000, 2000))

        self.status_card = BoxLayout(orientation='vertical', padding=30, spacing=15, size_hint=(1, 0.75))
        with self.status_card.canvas.before:
            self.card_color = Color(*CLR_CARD)
            self.card_rect = RoundedRectangle(radius=[25], size=self.status_card.size, pos=self.status_card.pos)
        self.status_card.bind(size=self.update_card, pos=self.update_card)

        self.driver_label = Label(text="SCANNING...", font_size='18sp', color=(0.8, 0.8, 0.8, 1))
        self.zone_label = Label(text="LOCATING...", font_size='18sp', color=(0.8, 0.8, 0.8, 1))
        self.final_label = Label(text="SYSTEM READY", font_size='32sp', bold=True)

        self.status_card.add_widget(Label(size_hint_y=0.2))
        self.status_card.add_widget(self.driver_label)
        self.status_card.add_widget(self.zone_label)
        self.status_card.add_widget(self.final_label)
        self.status_card.add_widget(Label(size_hint_y=0.2))

        stop_btn = ModernButton(text="STOP MONITORING", size_hint=(1, None), height='70dp')
        stop_btn.bg_color.rgba = CLR_DANGER
        stop_btn.bind(on_press=self.stop_monitoring)

        main_view.add_widget(self.status_card)
        main_view.add_widget(stop_btn)
        self.monitor_screen.add_widget(main_view)

    def update_card(self, instance, value):
        self.card_rect.pos = instance.pos
        self.card_rect.size = instance.size

    def get_data(self, dt):
        if not self.monitoring: return
        try:
            res = requests.get(f"http://10.137.111.177:5000/status?t={time.time()}", timeout=0.8)
            data = res.json()
            final = data.get("final", "SAFE")
            
            self.driver_label.text = f"DRIVER: {data.get('driver', '--')}"
            self.zone_label.text = f"LOCATION: {data.get('zone', '--')}"

            if final == "SAFE":
                self.update_status("NORMAL", CLR_SAFE)
                self.stop_sound()
            elif final in ["DROWSY", "ALERT"]:
                self.update_status("DROWSINESS DETECTED", CLR_DANGER)
                self.play_sound()
            elif final == "ZONE_WARNING":
                self.update_status("CAUTION: ZONE AHEAD", CLR_WARN)
                self.play_sound()
            else:
                self.update_status(final, (0.5, 0.5, 0.5, 1))
                self.stop_sound()
        except:
            self.update_status("OFFLINE", (0.3, 0.3, 0.3, 1))
            self.stop_sound()

    def update_status(self, text, color):
        if hasattr(self, 'final_label'):
            self.final_label.text = text
            Animation(rgba=color, duration=0.3).start(self.card_color)

    def stop_monitoring(self, instance):
        self.monitoring = False
        try: requests.get("http://10.137.111.177:5000/stop", timeout=0.5)
        except: pass
        Clock.unschedule(self.get_data)
        self.stop_sound()
        self.sm.current = 'home'

    def play_sound(self):
        if self.sound and not self.alarm_playing:
            self.sound.loop = True
            self.sound.play()
            self.alarm_playing = True

    def stop_sound(self):
        if self.sound and self.alarm_playing:
            self.sound.stop()
            self.alarm_playing = False

if __name__ == '__main__':
    DriverApp().run()
