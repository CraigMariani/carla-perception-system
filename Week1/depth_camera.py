import carla
import numpy as np
import cv2
import time






client = carla.Client("localhost", 2000)
client.set_timeout(10.0)

world = client.get_world()
blueprints = world.get_blueprint_library()

depth_bp = world.get_blueprint_library().find(
    'sensor.camera.depth'
)

depth_bp.set_attribute('image_size_x', '1280')
depth_bp.set_attribute('image_size_y', '720')
depth_bp.set_attribute('fov', '90')

camera_transform = carla.Transform(carla.Location(x=-6, z=3),
    carla.Rotation(pitch=-15)) # roof cam

# vehicle_bp = blueprints.filter("vehicle")[9] # coca cola truck
# vehicle_bp = blueprints.filter("vehicle")[10] # 18 wheeler
# vehicle_bp = blueprints.filter("vehicle")[21] # taxi
# vehicle_bp = blueprints.filter("vehicle")[27] # bus
vehicle_bp = blueprints.filter("vehicle")[30] # Tesla truck
spawn_point = world.get_map().get_spawn_points()[2]

vehicle = world.spawn_actor(vehicle_bp, spawn_point)


depth_camera = world.spawn_actor(
    depth_bp,
    camera_transform,
    attach_to=vehicle
)

# depth_camera.listen(process_img)
vehicle.set_autopilot(True)
depth_camera.stop()
depth_camera.destroy()
vehicle.destroy()
cv2.destroyAllWindows()
