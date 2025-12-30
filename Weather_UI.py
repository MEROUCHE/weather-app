import sys
import requests
from dotenv import load_dotenv
import os
from PyQt5.QtCore import Qt
from PyQt5.QtWidgets import QApplication, QPushButton, QLabel, QHBoxLayout, QVBoxLayout, \
    QWidget, QLineEdit
from PyQt5.QtGui import QIcon, QPixmap, QFont



class MyWindow(QWidget):
    url = "https://api.openweathermap.org/data/2.5/weather"

    load_dotenv()
    if "API_KEY" not in os.environ:
        raise RuntimeError("Missing API_KEY. See README.")

    API_KEY = os.getenv("API_KEY")


    def __init__(self):
        super().__init__()
        self.weather = None
        self.city_Name = None


        self.setWindowTitle("Weather")
        self.setGeometry(500, 300, 500, 300)

        self.enter_btn = QPushButton("Enter",self)
        self.enter_btn.setIcon(QIcon.fromTheme("window-open"))
        self.label_enter = QLabel("Enter a city name:",self)
        self.input = QLineEdit(self)

        self.input.setPlaceholderText("enter city name")

        self.temp = QLabel("",self)
        self.clouds = QLabel("",self)
        self.clouds_des = QLabel("",self)
        self.rest = QLabel("",self)

        self.temp.setStyleSheet("color: transparent; background: transparent;")
        self.clouds.setStyleSheet("color: transparent; background: transparent;")
        self.rest.setStyleSheet("color: transparent; background: transparent;")

        self.initUI()




    def initUI(self):

        Vbox = QVBoxLayout()
        VboxLabel = QVBoxLayout()
        HboxInput = QHBoxLayout()
        HboxCL = QHBoxLayout()
        VboxRest = QVBoxLayout()

        VboxLabel.addWidget(self.label_enter)
        VboxLabel.setAlignment(Qt.AlignCenter)
        self.label_enter.setStyleSheet("""
            font-size:20pt;
        """)

        HboxInput.addWidget(self.input)
        self.input.setFixedSize(400,50)
        self.input.setFont(QFont("Arial",20))
        HboxInput.addWidget(self.enter_btn)
        self.enter_btn.setFixedSize(100,50)

        HboxCL.addWidget(self.clouds)
        HboxCL.addWidget(self.clouds_des)

        VboxRest.addWidget(self.temp)
        VboxRest.addWidget(self.rest)
        VboxRest.addLayout(HboxCL)

        VboxRest.setAlignment(Qt.AlignCenter)

        Vbox.addLayout(VboxLabel)
        Vbox.addLayout(HboxInput)
        Vbox.addLayout(VboxRest)

        Vbox.setAlignment(Qt.AlignCenter)

        self.setLayout(Vbox)

        self.enter_btn.clicked.connect(self.call_city)
        self.input.returnPressed.connect(self.call_city)

        self.temp.setObjectName("temp")
        self.clouds_des.setObjectName("clouds")
        self.rest.setObjectName("rest")
        Vbox.setObjectName("weather")

        self.setStyleSheet("""
            QWidget {
                background-color: rgb(73,129,243);
            }
            QPushButton{
            background-color: rgb(73,129,243);
            color: white;}
            
            QPushButton:hover{
            background-color: green;}
            
            QLineEdit{
            background-color: rgb(73,129,243);
            color: white;}
            
            QLabel {
            background-color: rgb(73,129,243);
            font-size: 20pt;
            color: white;}
            QVBoxLayout#weather{
            background-color: rgb(255,255,255);}
            
        """)



    def get_weather(self):


        params = {
            "q": self.city_Name,
            "appid": self.API_KEY,
            "units": "metric"  # Celsius
        }


        try:
            response = requests.get(self.url, params=params)
            data = response.json()
            if response.status_code != 200:
                self.weather = None
                self.msg = data.get("message", "City not found")
                return
            weatherAll = {"name": data['name'],
                              "country": data['sys']['country'],
                              "windSpeed": data['wind']['speed'],
                              "temp": data['main']['temp'],
                              "description": data['weather'][0]['description'],
                              "feelslike": data['main']['feels_like']}
            self.weather= weatherAll
        except requests.exceptions.HTTPError as e:
            match e.response.status_code:
                case 400:
                    self.msg = "Bad Request"
                case 401:
                    self.msg = "Unauthorized"
                case 403:
                    self.msg = "Forbidden"
                case 404:
                    self.msg = "there is no such city"
                case 500:
                    self.msg = "Internal Server Error"
                case 502:
                    self.msg = "Bad Gateway"
                case 504:
                    self.msg = "Service Unavailable"
                case 505:
                    self.msg = "Internal Server Error"
                case _:
                    self.msg = f"{e.request}"

            self.weather= None


        except requests.exceptions.RequestException:
            self.msg = "request error"
            self.weather = None
        except requests.exceptions.ConnectionError:
            self.msg = "Connection error"
            self.weather = None








    def call_city(self):
        self.city_Name= self.input.text()
        self.label_enter.setText(self.city_Name)
        self.input.clear()
        self.get_weather()
        self.show_weather()


    def show_weather(self):

        if self.weather == None:
            self.label_enter.setText(self.msg)
            self.temp.setStyleSheet("color: transparent; background: transparent;")
            self.clouds.setStyleSheet("color: transparent; background: transparent;")
            self.clouds_des.setStyleSheet("color: transparent; background: transparent;")
            self.rest.setStyleSheet("color: transparent; background: transparent;")
            self.clouds.clear()
            return

        self.temp.setStyleSheet("color: white;")
        self.clouds_des.setStyleSheet("color: white;")
        self.rest.setStyleSheet("color: white;")

        self.temp.setText(str(self.weather["temp"])+" C°")
        self.clouds_des.setText(self.weather["description"])
        self.rest.setText(self.weather["country"])

        if self.weather["description"] == "few clouds":
            pixmap = QPixmap("imgs/fewClouds.png")
        elif self.weather["description"] == "scattered clouds":
            pixmap = QPixmap("imgs/cloud1.png")
        elif self.weather["description"] == "broken clouds":
            pixmap = QPixmap("imgs/cloud2.png")
        else:
            if self.msg != "Nothing scanned!":
                pixmap = QPixmap("imgs/cloud3.png")



        if pixmap.isNull():
            self.clouds.clear()  # If image not found, remove previous
        else:
            self.clouds.setPixmap(pixmap)
            self.clouds.setScaledContents(True)
            self.clouds.resize(pixmap.width(), pixmap.height())

            # Reset values
        self.weather = None
        self.msg = "Nothing scanned!"
        self.city_Name = None





if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = MyWindow()
    window.show()
    sys.exit(app.exec_())