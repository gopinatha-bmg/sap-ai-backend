import requests 

url = "https://s42023.demo23.com:8117/sap/opu/odata4/iwngw/notification/default/iwngw/notification_srv/0001/GetBadgeNumber()"

response = requests.get(
    url,
    auth=("s4hana1", "welcome@34"),
    verify=False  # only for testing
)

print("Status:", response.status_code)
print("Response:", response.text)

