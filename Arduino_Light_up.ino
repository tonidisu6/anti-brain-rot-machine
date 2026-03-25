const int echo = 13;
const int trig = 12;
int LED1 = 3;

int duration = 0;
int distance = 0;

void setup() {
    pinMode(trig, OUTPUT);
    pinMode(echo, INPUT);
    pinMode(LED1, OUTPUT);
    Serial.begin(9600);
}

void loop() {
    digitalWrite(trig, HIGH);
    delay(1000);
    digitalWrite(trig, LOW);

    duration=pulseIn(echo, HIGH);
    distance= (duration/2)/28.5;

    if (distance<20) {
        digitalWrite(LED1, HIGH);
    }

    Serial.println(distance);

    // Send simple trigger over serial
    if (distance < 20) {
        Serial.println("CLOSE");
    } else {
        Serial.println("FAR");
    }

    delay(100);
}
