import carla
import numpy as np
import cv2
import time
from ultralytics import YOLO
import pprint


model = YOLO("yolov8n.pt")
IM_WIDTH = 640
IM_HEIGHT = 480

frame_count = 0 
latest_frame = None
prev_time = time.time()

def process_img(image):
    # # for capturing frames
    # global frame_count
    # img = np.frombuffer(image.raw_data, dtype=np.uint8)
    # img = img.reshape((IM_HEIGHT, IM_WIDTH, 4))
    # img = img[:, :, :3]
    # cv2.imshow("CARLA Camera", img)
    # cv2.waitKey(1)
    # if frame_count % 30 == 0:
    #     filename = f"data/screenshots/frame_{int(time.time())}.png"
    #     cv2.imwrite(filename, img)
    #     print("Saved:", filename)
    # frame_count += 1

    # for yolo model
    global latest_frame
    # display byte stream of raw data
    # print('byte stream')
    # print(image.raw_data)
    # take byte steam and interpret every byte as an unsigned 8-bit number
    # CV Pipeline 2
    img = np.frombuffer(image.raw_data, dtype=np.uint8) # (converts raw sensor data into numbers for yolo model)
    
    # display numpy array
    # print('numpy array of byte stream')
    # print(img)
    # numbers that represent and image (height x width x channels (RGB))
    img = img.reshape((IM_HEIGHT, IM_WIDTH, 4)) # each pixel at row (x) amd column y has RGBA values
    # print('reshaped numpy array into an image')
    # print(img)
    img = img[:, :, :3] # removes the alpha channel
    print('reshaped numpy array image without alpha channel')
    print(img)
    #  CV Pipeline 3
    latest_frame = img.copy() # update the latest camera frame with a copy of current image array
    # results = model(img, verbose=False)

    # annotated = results[0].plot()

    # cv2.imshow("YOLO Detection", annotated)
    # cv2.waitKey(1)

client = carla.Client("localhost", 2000)
client.set_timeout(10.0)

world = client.get_world()
blueprints = world.get_blueprint_library()

vehicle_bp = blueprints.filter("vehicle")[0]
spawn_point = world.get_map().get_spawn_points()[0]
vehicle = world.spawn_actor(vehicle_bp, spawn_point)

camera_bp = blueprints.find("sensor.camera.rgb")
camera_bp.set_attribute("image_size_x", str(IM_WIDTH))
camera_bp.set_attribute("image_size_y", str(IM_HEIGHT))
#camera_bp.set_attribute("fov", "110")

# camera_transform = carla.Transform(carla.Location(x=1.5, z=2.4)) # dash cam
camera_transform = carla.Transform(carla.Location(x=-6, z=3), 
    carla.Rotation(pitch=-15)) # roof cam
camera = world.spawn_actor(camera_bp, camera_transform, attach_to=vehicle)

#camera.listen(lambda image: process_img(image))
# simulator calls the process image method to stream camera frames into the perception pipeline 
camera.listen(process_img)  # CV pipeline
vehicle.set_autopilot(True)

try:
    while True:
        # time.sleep(1)
        if latest_frame is not None:

            # results = model(latest_frame, verbose=False)
            # detect useful objects with 50 percent confidence threshold
            # 0 = person
            # 2 = car
            # 7 = truck

            # each frame from processing is passed into yolo detection model
            results = model(latest_frame, 
                conf=0.5, 
                # classes=[0, 2, 7], 
                verbose=False) 
            annotated = results[0].plot()


            current_time = time.time()
            fps = 1 / (current_time - prev_time)
            prev_time = current_time

            cv2.putText(
                annotated,
                f"FPS: {fps:.2f}",
                (10, 30),
                cv2.FONT_HERSHEY_SIMPLEX,
                1,
                (0, 255, 0),
                2
            )

            cv2.imshow("YOLO Detection", annotated)



        if cv2.waitKey(1) == 27:
            break


except KeyboardInterrupt:
    camera.stop()
    camera.destroy()
    vehicle.destroy()
    cv2.destroyAllWindows()