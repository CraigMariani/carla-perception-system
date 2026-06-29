######
## ADAS Advanced Driver Automation System
######
import carla
import numpy as np
import cv2
import time
from ultralytics import YOLO

model = YOLO("yolov8n.pt")
IM_WIDTH = 640
IM_HEIGHT = 480

frame_count = 0 
latest_frame = None
prev_time = time.time()

def process_img(image):

    global latest_frame

    img = np.frombuffer(image.raw_data, dtype=np.uint8)
    img = img.reshape((IM_HEIGHT, IM_WIDTH, 4))
    img = img[:, :, :3]

    latest_frame = img.copy()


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
camera.listen(process_img)
vehicle.set_autopilot(True)

try:
    while True:
        # time.sleep(1)
        if latest_frame is not None:




            ego_location = vehicle.get_location()
            closest_distance = float("inf")
            closest_vehicle = None
            all_vehicles = world.get_actors().filter("vehicle.*")

            for other_vehicle in all_vehicles:

                if other_vehicle.id == vehicle.id:
                    continue

                distance = ego_location.distance(
                    other_vehicle.get_location()
                )

                # print(
                #     f"Vehicle {other_vehicle.id} "
                #     f"Distance: {distance:.1f} m"
                # )

                if distance < closest_distance:

                    closest_distance = distance
                    closest_vehicle = other_vehicle

            if closest_vehicle:

                print(
                    f"Closest vehicle: "
                    f"{closest_vehicle.id}"
                )

                print(
                    f"Distance: "
                    f"{closest_distance:.1f} m"
                )
            # results = model(latest_frame, verbose=False)
            # detect useful objects with 50 percent confidence threshold
            # 0 = person
            # 2 = car
            # 7 = truck



            results = model(latest_frame, 
                conf=0.5, 
                # classes=[0, 2, 7], 
                verbose=False) 
            annotated = results[0].plot()


            current_time = time.time()
            fps = 1 / (current_time - prev_time)
            prev_time = current_time

            # cv2.putText(
            #     f"FPS: {fps:.2f}",
            #     (10, 30),
            #     cv2.FONT_HERSHEY_SIMPLEX,
            #     1,
            #     (0, 255, 0),
            #     2
            # )
            
            cv2.putText(
                annotated,
                f"Nearest Vehicle: {closest_distance:.1f} m",
                (10, 70),
                cv2.FONT_HERSHEY_SIMPLEX,
                1,
                (0, 255, 255),
                2)


            cv2.imshow("YOLO Detection", annotated)



        if cv2.waitKey(1) == 27:
            break


except KeyboardInterrupt:
    camera.stop()
    camera.destroy()
    vehicle.destroy()
    cv2.destroyAllWindows()