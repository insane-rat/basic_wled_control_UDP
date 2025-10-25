import socket
import time
import colorsys
from threading import Thread,Lock
from zeroconf import ServiceBrowser, ServiceStateChange, Zeroconf


wled_ips = []

def on_service_state_change(zeroconf, service_type, name, state_change):
    """Callback function to handle mDNS service state changes."""
    if state_change is ServiceStateChange.Added:
        info = zeroconf.get_service_info(service_type, name)
        if info:
            addresses = [socket.inet_ntoa(addr) for addr in info.addresses]
            # WLED devices typically have a default mDNS name like `wled-XXXXXX.local`
            # and a port, so we can check if it matches that pattern.
            # You can also set a custom mDNS name in the WLED config.
            if "wled" in name:
                #print(f"Discovered WLED device: {name}")
                #print(f"  IP Address(es): {addresses}")
                #print(f"  Port: {info.port}")
                wled_ips.extend(addresses)

def find_wled_ips():
    """Starts the discovery process and returns the found IP addresses."""
    # Create a Zeroconf instance
    zeroconf = Zeroconf()
    
    # Browse for services of type _wled._tcp.local.
    # WLED devices broadcast themselves using the mDNS service type _wled._tcp.local.
    browser = ServiceBrowser(zeroconf, "_wled._tcp.local.", handlers=[on_service_state_change])
    
    try:
        # Give the browser time to find devices on the network
        print("Searching for WLED devices on the local network...")
        time.sleep(1)
    finally:
        # Clean up resources
        zeroconf.close()
    
    return wled_ips


# --- Configuration ---
WLED_IP = '192.168.1.11'  # Replace with your WLED's IP address
WLED_PORT = 21324  # Default UDP Realtime port
NUM_LEDS = 60  # Replace with the number of LEDs in your strip
SEND_INTERVAL = 0.005 * 5
protocol_id = 2
timeout = 1
header = bytes([protocol_id, timeout])

color_data = bytes([255, 255, 255])
blank = bytes([50,50,50])


def effect1():
	try:
		sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
		print(f"sending effect1 to {WLED_IP}:{WLED_PORT}. Press q to stop\n")
		hue_step = 1.0 / 360.0
		current_hue = 0.0
		while(choice == '1'):
			rgb_float = colorsys.hsv_to_rgb(current_hue, 1.0, 1.0) #hue,saturation,brightness
			red = int(rgb_float[0] * 255)
			green = int(rgb_float[1] * 255)
			blue = int(rgb_float[2] * 255)
			color_bytes = bytes([red, green, blue])
			payload = header + color_bytes * NUM_LEDS
			sock.sendto(payload, (WLED_IP, WLED_PORT))
			current_hue += hue_step
			if current_hue >= 1.0:
				current_hue = 0.0
			time.sleep(SEND_INTERVAL)

	except KeyboardInterrupt:
		print("\nStopping UDP transmission.")
	except socket.error as e:
		print(f"Error sending packet: {e}")
	finally:
		sock.close()


def effect2():
	forward = True
	i = 1
	try:
		sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
		print(f"sending effect2 to {WLED_IP}:{WLED_PORT}. Press q to stop\n")
		hue_step = 1.0 / 360.0
		current_hue = 0.0
		while(choice == '2'):
			rgb_float = colorsys.hsv_to_rgb(current_hue, 1.0, 1.0) #hue,saturation,brightness
			red = int(rgb_float[0] * 255)
			green = int(rgb_float[1] * 255)
			blue = int(rgb_float[2] * 255)
			color_bytes = bytes([red, green, blue])
			payload = header + color_bytes *i + blank * (NUM_LEDS - i)
			if(forward):
				i += 1
				if(i>=60):
					forward = False
			else:
				i -= 1
				if(i<=1):
					forward = True
				
			sock.sendto(payload, (WLED_IP, WLED_PORT))
			current_hue += hue_step
			if current_hue >= 1.0:
				current_hue = 0.0
			time.sleep(SEND_INTERVAL)
	
	except KeyboardInterrupt:
		print("\nStopping UDP transmission.")
	except socket.error as e:
		print(f"Error sending packet: {e}")
	finally:
		sock.close()
	






def effect3():
	forward = True
	i = 1
	try:
		sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
		print(f"sending effect3 to {WLED_IP}:{WLED_PORT}. Press q to stop\n")
		hue_step = 1.0 / 360.0
		current_hue = 0.0
		while(choice == '3'):
			rgb_float = colorsys.hsv_to_rgb(current_hue, 1.0, 1.0) #hue,saturation,brightness
			red = int(rgb_float[0] * 255)
			green = int(rgb_float[1] * 255)
			blue = int(rgb_float[2] * 255)
			color_bytes = bytes([red, green, blue])
			
			if(forward):
				payload = header + color_bytes *i + blank * (NUM_LEDS - i)
				i += 1
				if(i>=60):
					forward = False
			else:
				payload = header + blank * (NUM_LEDS - i) + color_bytes * i  
				i -= 1
				if(i<=1):
					forward = True
				
			sock.sendto(payload, (WLED_IP, WLED_PORT))
			current_hue += hue_step
			if current_hue >= 1.0:
				current_hue = 0.0
			time.sleep(SEND_INTERVAL)
	
	except KeyboardInterrupt:
		print("\nStopping UDP transmission.")
	except socket.error as e:
		print(f"Error sending packet: {e}")
	finally:
		sock.close()




if __name__ == "__main__":
	found_ips = find_wled_ips()
	print("\n--- Discovery complete ---")
    
	if found_ips:
		print("Found the following WLED IP addresses:")
		for ip in found_ips:
			print(f"- {ip}")
	else:
		print("No WLED devices found.")
	if(len(found_ips) == 1):
		WLED_IP = found_ips[0]
	elif(len(found_ips) > 1):
		print("there are multiple wled devices on this network using default ip: "+WLED_IP)
	elif(len(found_ips) == 0):
		print("there are no wled devices on this network using default ip: "+WLED_IP)

		


	choice = input("enter 1,2,3 or q to quit : ")
	prevchoice = 'q'
	changed = False

	while((choice != 'q')):
		if(choice == '1' and (choice != prevchoice)):
			t = Thread(target=effect1 )
			t.start()
		elif(choice == '2' and (choice != prevchoice)):
			t = Thread(target=effect2)
			t.start()
		elif(choice == '3' and (choice != prevchoice)):
			t = Thread(target=effect3)
			t.start()
		prevchoice = choice
		choice = input("enter 1,2,3 or q to quit : ")


		


