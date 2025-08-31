import os
from winotify import Notification
import schedule
import time

script_dir = os.path.dirname(os.path.abspath(__file__))
icon_path = os.path.join(script_dir, "images.ico")

def notify_job():
    toast = Notification(
        app_id="My Custom App",
        title="Important Update",
        msg="A message for you.",
        icon=icon_path
    )
    
    toast.add_actions("More Details", "https://www.example.com") 
    
    toast.show()
    print("Notification sent.")

schedule.every(10).seconds.do(notify_job)

print("Scheduler started. Notifications will appear every 10 seconds.")
while True:
    schedule.run_pending()
    time.sleep(1)