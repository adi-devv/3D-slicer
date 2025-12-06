import os
import time
import vmbpy as vmb
import imageio.v2 as imageio
import os
import os
import time
import imageio.v2 as imageio

def acquire_and_save_image(cam, folder, filename, timeout_ms=5000):
    # Ensure output folder exists
    os.makedirs(folder, exist_ok=True)

    # Retry mechanism (camera may drop frames)
    for attempt in range(3):
        try:
            frame = cam.get_frame(timeout_ms=timeout_ms)
            break
        except Exception as e:
            print(f"[WARNING] Frame timeout (attempt {attempt+1}/3). Restarting stream...")
            try:
                cam.stop_streaming()
            except:
                pass
            time.sleep(0.2)
            cam.start_streaming()
            time.sleep(0.2)
    else:
        print("[ERROR] Failed to get frame after 3 attempts. Skipping...")
        return  # Skip this frame safely

    # Convert frame to numpy
    img = frame.as_numpy_ndarray()

    # Fix single channel with extra dimension
    if len(img.shape) == 3 and img.shape[2] == 1:
        img = img.squeeze(axis=2)

    # Convert 16-bit to 8-bit
    if img.dtype == 'uint16':
        img = (img / 256).astype('uint8')

    # Flip upside down
    img = img[::-1, :]

    # Save the image
    save_path = os.path.join(folder, f"{filename}.png")
    imageio.imwrite(save_path, img)

    print(f"Saved: {save_path}")

def main():
    img_folder = os.getcwd()#input("Enter image save folder: ").strip()
    if not img_folder:
        img_folder = "images"
    count = int(input("Enter how many images to acquire: "))

    with vmb.VmbSystem.get_instance() as vmb_system:
        cams = vmb_system.get_all_cameras()
        if not cams:
            raise RuntimeError("No Allied Vision camera detected.")

        # Select the first available camera
        with cams[0] as cam:
            print(f"Using camera: {cam.get_name()} ({cam.get_id()})")
            exposure_feature = cam.get_feature_by_name("ExposureTime")
            gain_feature = cam.get_feature_by_name("Gain")
            exposure_feature.set(100000)  # Set exposure time to 2000 microseconds
            gain_feature.set(0)         # Set gain to 0 dB
            print(f"Current Exposure Time: {exposure_feature.get()}")
            print(f"Current Gain: {gain_feature.get()}")

            for i in range(count):
                acquire_and_save_image(cam, img_folder, filename=f"image_{i+1:04d}")
                time.sleep(0.2)  # slight pause between frames if needed

if __name__ == "__main__":
    main()
