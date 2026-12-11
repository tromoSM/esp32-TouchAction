#include <ESP32Servo.h>
#include <SocketIOclient.h>
#include <WebSockets.h>
#include <WebSocketsClient.h>
#include <WebSocketsNetworkClient.h>
#include <WebSocketsNetworkClientSecure.h>
#include <WebSocketsServer.h>
#include <WebSocketsVersion.h>
#include <WiFi.h>
#include <thread>
#include <atomic>

#define LED 2
#define PLAY 4
#define PORT 80

const char* SSID="WIFI_SSID";
const char* PASSW="WIFI_PASSWORD";

WebSocketsServer webSocket=WebSocketsServer(PORT);
IPAddress local_ip(192,168,1,67);
IPAddress subnet(255,255,255,0);
IPAddress gateway(192,168,1,1);
IPAddress primaryDNS(1,1,1,1);
IPAddress secondaryDNS(8,8,8,8);

void webSocketEvent(byte num, WStype_t type, uint8_t * payload, size_t length){
 if(type==WStype_TEXT){
  String message=String((char*)payload).substring(0,length);
  if(message=="off"||message=="on"){
  }
  else if(message=="info"){
    webSocket.sendTXT(num,"yo");
  }
 }
 else if(type==WStype_CONNECTED){
  Serial.println("Device connected");
 }
 else{
  Serial.println(type);
 }
}

void setup() {
  // topservo.attach(18);
  // bottomservo.attach(19);
  Serial.begin(115200);
  if(!WiFi.config(local_ip,gateway,subnet,primaryDNS,secondaryDNS)){
    Serial.println("failed to configure static ip");
  }
  pinMode(2,OUTPUT);
  pinMode(PLAY,INPUT);
  pinMode(12,INPUT);
  pinMode(13,INPUT);
  pinMode(14,INPUT);
  pinMode(15,INPUT);
  pinMode(27,INPUT);

  WiFi.begin(SSID,PASSW);
  while (WiFi.status()!=WL_CONNECTED){
    Serial.println("couldnt connect to wifi : waiting");
    for(int i=0;i<5;i++){
      digitalWrite(LED,HIGH);
      delay(100);
      digitalWrite(LED,LOW); 
      delay(100);
    }
  }
  Serial.println(WiFi.localIP());
  webSocket.begin();
  webSocket.onEvent(webSocketEvent);
}

void loop() {
  webSocket.loop();
  String pin4="PIN_4|"+ String(touchRead(PLAY));
  String pin12="PIN_12|"+ String(touchRead(12));
  String pin14="PIN_14|"+ String(touchRead(14));
  String pin15="PIN_15|"+ String(touchRead(15));
  String pin13="PIN_13|"+ String(touchRead(13));
  String pin27="PIN_27|"+ String(touchRead(27));

  webSocket.broadcastTXT(pin4);                                 
  webSocket.broadcastTXT(pin12);
  webSocket.broadcastTXT(pin13);                                                                                                         
  webSocket.broadcastTXT(pin14);
  webSocket.broadcastTXT(pin15);
  webSocket.broadcastTXT(pin27);

  if(touchRead(PLAY)<40 || touchRead(13)<30 || touchRead(27)<30){
    digitalWrite(LED,HIGH);
  }
  else{
    digitalWrite(LED,LOW);
  }
  delay(50);
}
