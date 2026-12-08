import time

import ttkbootstrap as ttk
import api
import datetime
from fan import PWMMotor

timeLabel = None

# return the current time as a formatted string ready to be displayed
def getCurrentTime():
  return datetime.datetime.now().strftime("%H:%M:%S")

def toggleFullscreen(none):
  r"""
  Function for toggling the fullscreen mode
  :return:
  """
  isFullscreen = window.attributes("-fullscreen")
  window.attributes("-fullscreen", not isFullscreen)

# draw and redraw the whole GUI on a refresh event
def drawWindow(main):
  global timeLabel
  apiData, stationName = api.getData() # collect data from API

  # remove the old GUI from the window
  for child in main.winfo_children():
    child.destroy()

  # Frame for the header
  headerFrame = ttk.Frame(main, height=40)
  headerFrame.pack(fill="x")
  headerFrame.columnconfigure((0, 1, 2), weight=1, uniform="col")

  stationLabel = ttk.Label(headerFrame, text=stationName, font=("Arial", 32))
  stationLabel.grid(row=0, column=1)

  timeLabel = ttk.Label(headerFrame, text=getCurrentTime(), font=("Arial", 20))
  timeLabel.grid(row=0, column=2)

  # Frame for the body
  bodyFrame = ttk.Frame(main)
  bodyFrame.pack(fill="x")

  # iterate over each line in results
  for result in apiData:

    resultFrame = ttk.Frame(bodyFrame)
    resultFrame.pack(fill="x")

    # horizontal seperator
    topSeperator = ttk.Separator(resultFrame, orient="horizontal")
    topSeperator.grid(row=0, column=0, columnspan=4, sticky="ew", pady=4)

    # configure correct division
    resultFrame.columnconfigure(0, weight=0)
    resultFrame.columnconfigure(1, weight=0)
    resultFrame.columnconfigure(2, weight=1)
    resultFrame.columnconfigure(3, weight=0)

    serviceNameLabel = ttk.Label(resultFrame, text=result["details"]["lineName"], font=("Arial", 16, "bold"), width=5, anchor="w")
    serviceNameLabel.grid(row=1, column=0, sticky="w")

    destinationLabel = ttk.Label(resultFrame, text=result["details"]["destination"], font=("Arial", 13, "bold"), padding=5)
    destinationLabel.grid(row=1, column=1, sticky="w")

    # draw max 3 onward stops
    nCalls = len(result["onwardCalls"]["calls"]) - 1
    if nCalls > 3:
      nCalls = 3

    if nCalls != 0:
      onwardCallsFrame = ttk.Frame(resultFrame, width=270, height=30)
      onwardCallsFrame.grid(row=1, column=2, sticky="w")

      for i in range(nCalls):
        callLabel = ttk.Label(onwardCallsFrame, text=result["onwardCalls"]["calls"][i], font=("Arial", 12))
        callLabel.grid(row=0, column=i, sticky="w", padx=3)

    rightFrame = ttk.Frame(resultFrame)
    rightFrame.grid(row=1, column=3, sticky="e")

    # Draw the quay. Red if the quay is changed
    quayLabel = ttk.Label(rightFrame, text=result["thisCall"]["estimatedQuay"], font=("Arial Black", 20), padding=5)
    if result["thisCall"]["otherQuay"]:
      quayLabel.config(foreground="red")
    quayLabel.grid(row=0, column=0, sticky="e")

    # Frame for holding the times
    timeFrame = ttk.Frame(rightFrame)
    timeFrame.grid(row=0, column=1, sticky="e")

    # display the timetabled time in the correct format
    timetabledTimeLabel = ttk.Label(timeFrame, text=result["thisCall"]["timetabledTime"].strftime("%H:%M:%S"), font=("Arial", 12), padding=2, width=8)
    timetabledTimeLabel.grid(row=0, column=0, sticky="e")

    # display the estimated time in the correct format
    estimatedTimeLabel = ttk.Label(timeFrame, text=result["thisCall"]["estimatedTime"].strftime("%H:%M:%S"), font=("Arial", 12, "bold"), padding=2, width=8)
    estimatedTimeLabel.grid(row=1, column=0, sticky="e")

    # change the color of the estimated time to red if the service is delayed
    if result["thisCall"]["delayed"]:
      estimatedTimeLabel.config(foreground="red")

  # set up the refresh button
  refreshButtonFrame = ttk.Frame(bodyFrame)
  refreshButtonFrame.pack()

  buttonStyle = ttk.Style()
  buttonStyle.configure('info.TButton', font=('Arial', 20))
  refreshButton = ttk.Button(refreshButtonFrame, text="Aktualisieren", command=lambda: drawWindow(window), bootstyle="info")
  refreshButton.pack(pady=5, padx=5)

# Updates only the time label
# is called every 50ms for accurate time display
def updateTime(root):
  timeLabel.config(text=getCurrentTime())
  root.after(50, lambda: updateTime(root))

# Updates the whole view
# is called every 20s
def redraw(root):
  drawWindow(root)
  root.after(20000, lambda: redraw(root))

# main
if __name__ == "__main__":

  # set up the fan control
  motor = PWMMotor(18)
  # start phase with full power to get things moving
  motor.setSpeed(1)
  time.sleep(1)
  # cut the power of the fan
  motor.setSpeed(0.47)

  # Set up the tk window
  window = ttk.App(theme="pulse-dark")
  window.title("Abfahrtsdisplay")
  window.geometry("720x1280")
  window.attributes("-fullscreen", True)

  # Hotkeys
  window.bind("<F11>", toggleFullscreen)
  window.bind("<F5>", lambda Event: drawWindow(window))

  # Time Label
  drawWindow(window)

  # init periodically tasks
  window.after(20000, lambda: redraw(window))
  window.after(50, lambda: updateTime(window))

  # start the GUI (blocking)
  window.mainloop()
