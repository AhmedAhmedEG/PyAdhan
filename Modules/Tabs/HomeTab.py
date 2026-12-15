from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QFrame,
    QLabel,
)
from PySide6.QtMultimedia import QMediaPlayer, QAudioOutput, QMediaDevices
from PySide6.QtCore import Qt, QTimer, QUrl, Signal
from PySide6.QtGui import QIcon

from Modules.Config import Config
from Modules.Utils import PrayerTimesDay, Card, GREEN, MUTED, TEXT

from datetime import datetime, timedelta
import random
import pickle
import os

import requests


class HomeTab(QWidget):
    adhan_started = Signal(str, str)  # prayer name, adhan caller

    def __init__(self):
        super().__init__()
        self.config = Config()
        self.prayer_names = {0: 'Fajr', 1: 'Dhuhr', 2: 'Asr', 3: 'Maghrib', 4: 'Isha'}
        self.today_prayer_times = None

        self.alarm_audio_output = QAudioOutput(self)
        self.alarm_player = QMediaPlayer(self)
        self.alarm_player.setAudioOutput(self.alarm_audio_output)

        self.adhan_audio_output = QAudioOutput(self)
        self.adhan_player = QMediaPlayer(self)
        self.adhan_player.setAudioOutput(self.adhan_audio_output)

        # Structure
        self.body = QVBoxLayout()
        self.body.setContentsMargins(14, 14, 14, 14)
        self.body.setSpacing(12)

        # Components
        self.hero = QFrame()
        self.hero.setObjectName('HeroCard')
        self.hero.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)

        hero_body = QVBoxLayout(self.hero)
        hero_body.setContentsMargins(20, 16, 20, 18)
        hero_body.setSpacing(0)

        self.hero_caption_lb = QLabel('NEXT PRAYER')
        self.hero_caption_lb.setObjectName('HeroCaption')

        self.next_prayer_lb = QLabel('—')
        self.next_prayer_lb.setObjectName('HeroSubtitle')

        self.counter_lb = QLabel('--:--:--')
        self.counter_lb.setObjectName('HeroCountdown')

        hero_top = QHBoxLayout()
        hero_top.addWidget(self.hero_caption_lb)
        hero_top.addStretch(1)
        hero_top.addWidget(self.next_prayer_lb)

        hero_body.addLayout(hero_top)
        hero_body.addWidget(self.counter_lb, alignment=Qt.AlignmentFlag.AlignCenter)

        self.prayer_times_container = Card('Today')
        self.prayer_times_container.outer.setSpacing(2)
        self.prayer_rows = []

        for i in range(5):
            row = QFrame()
            row.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
            row_body = QHBoxLayout(row)
            row_body.setContentsMargins(12, 7, 12, 7)

            name_lb = QLabel(self.prayer_names[i])
            time_lb = QLabel('--:--')
            row_body.addWidget(name_lb)
            row_body.addStretch(1)
            row_body.addWidget(time_lb)

            self.prayer_times_container.outer.addWidget(row)
            self.prayer_rows.append({'frame': row, 'name': name_lb, 'time': time_lb, 'state': None})
            self.set_row_state(i, 'upcoming')

        self.counter_timer = QTimer()
        self.counter_timer.setInterval(1000)


        # Assembly
        self.body.addWidget(self.hero)
        self.body.addWidget(self.prayer_times_container, 1)
        self.setLayout(self.body)

        self.last_adhan_played = None
        self.last_reminder_played = None

        # Functionality
        self.counter_timer.timeout.connect(lambda: self.tick())

        # Initialization
        self.counter_timer.start()
        self.update_prayer_times()

    def set_row_state(self, i, state):
        row = self.prayer_rows[i]
        if row['state'] == state:
            return
        row['state'] = state

        if state == 'next':
            row['frame'].setStyleSheet('QFrame {background: rgba(0, 128, 0, 0.10); border-radius: 8px;}')
            label_style = f'font-size: 19px; font-weight: 700; color: {GREEN}; background: transparent;'
        elif state == 'past':
            row['frame'].setStyleSheet('QFrame {background: transparent;}')
            label_style = f'font-size: 19px; font-weight: 500; color: {MUTED}; background: transparent;'
        else:
            row['frame'].setStyleSheet('QFrame {background: transparent;}')
            label_style = f'font-size: 19px; font-weight: 500; color: {TEXT}; background: transparent;'

        row['name'].setStyleSheet(label_style)
        row['time'].setStyleSheet(label_style)

    def stop_all_audio(self):
        self.adhan_player.stop()
        self.alarm_player.stop()
        self.adhan_player.setSource(QUrl())
        self.alarm_player.setSource(QUrl())

    def update_prayer_times(self, reset=False):
        prayer_times_day = None
        fetch_succeeded = False

        try:
            geo_res = requests.get('http://ip-api.com/json/', timeout=5)
            ip_geo_json = geo_res.json()

            params = {
                'latitude': ip_geo_json['lat'],
                'longitude': ip_geo_json['lon']
            }

            calc_method = int(self.config.settings['General']['Calculation Method'])
            if calc_method:
                params['method'] = calc_method

            adhan_res = requests.get(
                'https://api.aladhan.com/v1/timings',
                params=params,
                timeout=5
            )
            adhan_json = adhan_res.json()

            if adhan_json.get('code') == 200 and 'data' in adhan_json:
                prayer_times_day = PrayerTimesDay(adhan_json)
                os.makedirs('Resources', exist_ok=True)
                with open('Resources/PrayerTimesDay.pkl', 'wb') as f:
                    pickle.dump(prayer_times_day, f)
                fetch_succeeded = True

        except Exception as e:
            print(f"Error fetching fresh prayer times: {e}")

        if not fetch_succeeded:
            if os.path.isfile('Resources/PrayerTimesDay.pkl'):
                try:
                    with open('Resources/PrayerTimesDay.pkl', 'rb') as f:
                        prayer_times_day = pickle.load(f)
                except Exception as e:
                    print(f"Error loading prayer times cache: {e}")

        if prayer_times_day is not None:
            self.today_prayer_times = prayer_times_day.get_prayer_times(datetime.now().date())
        else:
            return

        for i in range(5):
            self.prayer_rows[i]['time'].setText(self.today_prayer_times[i].strftime('%I:%M %p'))

    def tick(self):
        current_time = datetime.now()

        if not self.today_prayer_times:
            self.update_prayer_times()
            if not self.today_prayer_times:
                return

        if self.today_prayer_times[0].date() != current_time.date():
            self.update_prayer_times()
            if not self.today_prayer_times:
                return

        next_prayer = 0
        for i in range(0, 5):
            prayer_time = self.today_prayer_times[i]
            adhan_reminder = int(self.config.settings['General']['Adhan Reminder'])

            if adhan_reminder:
                reminder_time = prayer_time - timedelta(minutes=adhan_reminder)

                if self.equale_times(current_time, reminder_time):
                    if self.last_reminder_played != (current_time.date(), i):
                        self.last_reminder_played = (current_time.date(), i)

                        if not self.alarm_player.isPlaying():
                            self.config.tray_icon.showMessage(f'{self.prayer_names[i]} Reminder',
                                                         f'{self.prayer_names[i]} After {adhan_reminder} Minutes',
                                                         QIcon("Resources/Icon.png"))

                            self.run_audio(self.alarm_player, 'Resources/Alarm.mp3')

            if self.equale_times(current_time, prayer_time):
                if self.last_adhan_played != (current_time.date(), i):
                    self.last_adhan_played = (current_time.date(), i)

                    if not self.adhan_player.isPlaying():
                        adhan_caller = int(self.config.settings['General']['Adhan Caller'])

                        if adhan_caller == 0:
                            adhan_caller = random.choice(range(1, len(self.config.ADHAN_CALLERS)))

                        adhan_sound = self.config.ADHAN_CALLERS[adhan_caller]
                        self.config.tray_icon.showMessage(
                            f'{self.prayer_names[i]} Is Calling',
                            adhan_sound,
                            QIcon("Resources/Icon.png")
                        )

                        self.run_audio(self.adhan_player, f'Resources/Adhan Callers/{adhan_sound}.mp3')
                        self.adhan_started.emit(self.prayer_names[i], adhan_sound)

            if current_time.time() < prayer_time.time():
                next_prayer = i
                break

        prayer_time = self.today_prayer_times[next_prayer]
        if current_time < prayer_time:
            delta = prayer_time - current_time

        else:

            if current_time.hour < 24:
                delta = prayer_time - current_time + timedelta(days=1)

            else:
                delta = current_time - prayer_time

        ts = delta.seconds
        m, s = divmod(ts, 60)
        h, m = divmod(m, 60)
        self.counter_lb.setText(f'{h:02}:{m:02}:{s:02}')
        self.next_prayer_lb.setText(f'{self.prayer_names[next_prayer]}  ·  {prayer_time.strftime("%I:%M %p")}')

        all_passed = current_time.time() >= self.today_prayer_times[4].time()
        for i in range(5):
            if i == next_prayer:
                self.set_row_state(i, 'next')
            elif i < next_prayer or (all_passed and i > next_prayer):
                self.set_row_state(i, 'past')
            else:
                self.set_row_state(i, 'upcoming')


    @staticmethod
    def equale_times(dt1, dt2):
        return (dt1.hour, dt1.minute, dt1.second) == (dt2.hour, dt2.minute, dt2.second)

    def run_audio(self, player, file_path):
        audio_outputs = QMediaDevices.audioOutputs()
        if not audio_outputs:
            return

        configured_device = self.config.settings["General"].get("Audio Output", "")
        matched_devices = [ad for ad in audio_outputs if ad.description() == configured_device]

        if matched_devices:
            output_device = matched_devices[0]
        else:
            default_device = QMediaDevices.defaultAudioOutput()
            if not default_device.isNull():
                output_device = default_device
            else:
                output_device = audio_outputs[0]

        audio_output = self.adhan_audio_output if player == self.adhan_player else self.alarm_audio_output
        audio_output.setDevice(output_device)

        abs_path = os.path.abspath(file_path)
        player.setSource(QUrl.fromLocalFile(abs_path))
        player.play()