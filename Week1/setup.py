import carla

# =============================
# CONNECT TO CARLA
# =============================
client = carla.Client("localhost", 2000)
client.set_timeout(10.0)

# world = client.load_world("Town10HD")
# world = client.load_world("Town01")
world = client.get_world()
# world.set_weather(carla.WeatherParameters.MidRainSunset)
world.set_weather(carla.WeatherParameters.ClearSunset)