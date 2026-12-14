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
#include <string>
#include <regex>
#include <ArduinoJson.h>

#define LED 2
#define PLAY 4
#define PORT 80

const char* SSID="WIFI_SSID";
const char* PASSW="WIFI_PASSWORD";
int GLOBAL_UPDATERATE=50; //delay for updating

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
  else if(message.startsWith("updateRate=")){
    try{
      message.replace("updateRate=","");
      GLOBAL_UPDATERATE=message.toInt();
      Serial.printf("update rate was set to %d.",GLOBAL_UPDATERATE);
      String perm=String("2*success|"+String(GLOBAL_UPDATERATE));
      webSocket.sendTXT(num,perm);
    }
    catch(const std::exception& e){
      String perm=String("2*"+GLOBAL_UPDATERATE);
      webSocket.sendTXT(num,perm);
    }
  }
 }
 else if(type==WStype_CONNECTED){
  Serial.println("Device connected");
 }
 else{
  Serial.println(type);
 }
}
void sendJson(JsonDocument& json){
  char buffer[256];
  size_t doc=serializeJson(json,buffer);
  webSocket.broadcastTXT(buffer,doc);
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
  pinMode(32,INPUT);
  pinMode(33,INPUT);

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
  WiFi.setSleep(false);
  Serial.println(WiFi.localIP());
  webSocket.begin();
  webSocket.onEvent(webSocketEvent);
}

void loop() {
  webSocket.loop();
  JsonDocument main;
  JsonObject readings=main["readings"].to<JsonObject>();
  main["updateRate"]=GLOBAL_UPDATERATE;

  int pin4=touchRead(4);
  int pin12=touchRead(12);
  int pin14=touchRead(14);
  int pin15=touchRead(15);
  int pin13=touchRead(13);
  int pin27=touchRead(27);
  int pin32=touchRead(32);
  int pin33=touchRead(33);

  readings["PIN_4"]=pin4;
  readings["PIN_12"]=pin12;
  readings["PIN_14"]=pin14;
  readings["PIN_15"]=pin15;
  readings["PIN_13"]=pin13;
  readings["PIN_27"]=pin27;
  readings["PIN_32"]=pin32;
  readings["PIN_33"]=pin33;

  sendJson(main);

  if(touchRead(PLAY)<40 || touchRead(13)<30 || touchRead(27)<30){
    digitalWrite(LED,HIGH);
  }
  else{
    digitalWrite(LED,LOW);
  }
  delay(GLOBAL_UPDATERATE);
}
