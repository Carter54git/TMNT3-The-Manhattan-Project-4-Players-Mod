import subprocess,concurrent.futures
with concurrent.futures.ThreadPoolExecutor(4) as pool:
 assert list(pool.map(lambda t:subprocess.call(['python','credits.py',t[:2],t[2],'proof']),['ru3','ru4','us3','us4']))==[0]*4
