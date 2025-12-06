import Motor_control_2 as mc
import Camera_control as cc
import time
import os
import serial
import vmbpy as vmb
import datetime
import tqdm

def chkdir(folder):
    if not os.path.exists(folder):
        os.makedirs(folder)

def acquisition_time(time_start, time_end):
    fmt = "%H_%M_%S"
    t_start = datetime.datetime.strptime(time_start, fmt)
    t_end = datetime.datetime.strptime(time_end, fmt)
    total_time = t_end - t_start
    total_minutes = total_time.total_seconds() / 60
    return total_minutes

def main():
    port = "COM8" #Change the COM as required
    baudrate =  115200
    ser = None
    simulated = False
    if port.upper() == 'SIM':
        print("Simulation mode: commands will be printed but not sent to serial.")
        simulated = True
    else:
        ser = serial.Serial(port, baudrate, timeout=1)
        time.sleep(1)  # Wait for GRBL to initialize
    step_size = int(input("Enter the step size in degrees: "))
    total_count = int(input("Enter total degrees to move: "))
    move_step = total_count/step_size
    time_start = datetime.datetime.now().strftime("%H_%M_%S")
    date = datetime.datetime.now().strftime("%d_%m_%Y")
    os.chdir("/Aadit/Projects/rotation")
    chkdir(date)
    current_dir = os.path.join(os.getcwd(), date)
    os.chdir(current_dir)
    chkdir(f"step_{step_size}_deg")
    img_folder = os.path.join(current_dir, f"step_{step_size}_deg")
    print(img_folder)
    if not img_folder:
        img_folder = "images"

    
    with vmb.VmbSystem.get_instance() as vmb_system:
        cams = vmb_system.get_all_cameras()
        if not cams:
            raise RuntimeError("No Allied Vision camera detected.")

        # Select the first available camera
        with cams[0] as cam:
            print(f"Using camera: {cam.get_name()}")
            exposure_feature = cam.get_feature_by_name("ExposureTime")
            gain_feature = cam.get_feature_by_name("Gain")
            exposure_feature.set(100000)  # Set exposure time to 2000 microseconds
            gain_feature.set(0)         # Set gain to 0 dB
            print(f"Current Exposure Time: {exposure_feature.get()}")
            print(f"Current Gain: {gain_feature.get()}")

            

            for i in tqdm.tqdm(range(int(move_step)+1)):
                # time.sleep(2)  # Small delay between movements
                mc.motor_movement(ser=ser, step=step_size)
                # Wait for motor to finish moving before capturing image
                if ser is not None:
                    stopped = mc.wait_for_idle(ser, timeout=20.0)
                    if not stopped:
                        print("Warning: motor did not report Idle within timeout; proceeding to capture anyway.")
                else:
                    # If no serial (simulation), allow a short delay
                    time.sleep(0.5)
                filename = f"frame_{step_size}_{i}"
                cc.acquire_and_save_image(cam=cam, folder=img_folder, filename=filename)
                time.sleep(0.2)

    ser.close()
    print("Operation finished.")
    time_end = datetime.datetime.now().strftime("%H_%M_%S")
    total_time = acquisition_time(time_start, time_end)
    total_acquisition_time_mins = round(total_time, 2)
    print(f"Total acquisition time: {total_acquisition_time_mins} minutes")

if __name__ == "__main__":
    main()