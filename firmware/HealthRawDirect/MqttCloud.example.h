#pragma once
// Copy to MqttCloud.h and fill in locally, or use configure_mqtt_cloud.py.
// Never commit real credentials. Placeholder configuration cannot connect.
constexpr char CLOUD_HOST[] = "YOUR_MQTT_HOST";
constexpr unsigned short CLOUD_PORT = 8883;
constexpr char CLOUD_USER[] = "YOUR_MQTT_USERNAME";
constexpr char CLOUD_PASSWORD[] = "YOUR_MQTT_PASSWORD";
// Paste the broker's actual trusted CA certificate between the delimiters.
// Do not disable TLS certificate verification.
constexpr char CLOUD_CA[] = R"PEM(
YOUR_BROKER_CA_CERTIFICATE
)PEM";
