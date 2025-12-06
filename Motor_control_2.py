import serial
import time

def motor_movement(ser,step=1):
    

    
    step_size = 0.005#float(input("Enter X step size (units, positive for +X): "))
    feed_rate = 50#float(input("Enter feed rate (units/min, F value for GRBL): "))
    # wait_time = float(input("Enter wait time between steps (seconds): "))
    number_steps_per_degree = 2.253#float(input("Enter number of steps per degree: "))
    degrees_to_move = step#int(input("Enter total degrees to move: "))
    num_steps = round(number_steps_per_degree * degrees_to_move)
    

    def send_x_move(ser_obj, step, feed, simulate=False):
        gcode_cmd = f"G91\nG1 X{step:.4f} F{feed:.1f}\nG90\n"
        ser_obj.write(gcode_cmd.encode())
        ser_obj.flush()
    
    for i in range(num_steps):
        send_x_move(ser, step_size, feed_rate)
        time.sleep(0.05)


def wait_for_idle(ser, timeout=10.0):
    
    if ser is None:
        return False

    deadline = time.time() + float(timeout)
    try:
        ser.write(b'?')
        ser.flush()
    except Exception:
        return False

    while time.time() < deadline:
        try:
            line = ser.readline().decode('utf-8', errors='ignore').strip()
        except Exception:
            line = ''

        if not line:
            # re-request status occasionally
            try:
                ser.write(b'?')
                ser.flush()
            except Exception:
                pass
            time.sleep(0.05)
            continue

        if 'Idle' in line or '<Idle' in line:
            return True

        time.sleep(0.02)

    return False
    

def main():

    port = "COM4"#input("Enter serial port (e.g., COM3) or type SIM to simulate: ").strip()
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
    for i in range(int(move_step)):
        motor_movement(ser,step_size)
        time.sleep(2)  # Small delay between movements

    
    
    ser.close()
    print("Operation finished.")
if __name__ == "__main__":
    main()
