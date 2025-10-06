import csv
import argparse
import pymongo
import pandas as pd
import ffmpeg
import subprocess
import openpyxl
from openpyxl.drawing.image import Image

counter = -1
xytech = "" 
frameLocation = ""
frames = ""
path = ""
parser = argparse.ArgumentParser()
parser.add_argument("--baselight",type=str,help="baselight filepath")
parser.add_argument("--xytech",type=str,help="baselight filepath")
parser.add_argument("--process",type=str,help="video file")
parser.add_argument("--clear",action='store_true',help='clear collection')
parser.add_argument("--outputXLS",action='store_true')
parser.add_argument("--outputCSV",action='store_true')
args = parser.parse_args()

myclient = pymongo.MongoClient("mongodb://localhost:27017/")
proj3DB = myclient["mydatabase"]
baselightColl = proj3DB["baselightCollection"]
xytechColl = proj3DB['xytechCollection']

def splitLocation(string): #removes baselight   
    location = string.split('/',2)[2].split(' ',1)[0]
    return location + '\n'

def splitframes(string): #remove frames from string
    frames = string.split(' ',1)[1]
    return frames

def findLocation(string):
    for i in xytechList:
        string = string.rstrip('\n')
        x = i.rstrip('\n').split('/',3)[3].split(' ')
        x = str(x[0])
        if string == x:
            return i
        else:
            continue    

def createFrameList(frames):
        frameList = frames.split(' ')
        frameList = [item.replace('\n','') for item in frameList]
        for item in frameList:
            if item.isdigit():   
                continue
            else:  
                frameList.remove(item)
        return frameList

def writeRow(frameLocation,tempstring):
    location = findLocation(frameLocation)
    framerow = [location,tempstring]
    csvwriter.writerow(framerow)

def get_video_length(videofile):
    probe = ffmpeg.probe(videofile)
    video_stream = next((stream for stream in probe['streams'] if stream['codec_type'] == 'video'), None)
    return float(video_stream['duration'])     

def frameToTimecode(frame):
    fps = 24
    hour = int(frame) / 86400
    min = (int(frame) / 1444) % 60
    sec = (int(frame) % 1440) / fps
    rem = int(frame) % fps
    return ( "%02d:%02d:%02d.%03d" % ( hour, min, sec, rem))

def convert_to_timecode(mark):
    if '-' in mark:
        range = mark.split('-')
        newrange= list()
        for item in range:
            newrange.append(frameToTimecode(item))
        newrange = '-'.join(newrange)
        return newrange
    else:
        return(frameToTimecode(mark))

def createThumbnail(time,counter):
    command = ['ffmpeg', '-i', 'FROM-ZERO_Demo-REEL_V01-04.mp4', '-ss', time, '-vframes','1', '-vf', 'scale=96x74','-y', 'output.png']
    subprocess.run(command)
    imgToXL(counter)

def imgToXL(counter):
    wb = openpyxl.load_workbook('output.xlsx')
    ws = wb.active
    row = counter
    img = Image('output.png')
    ws.add_image(img, f"{'D'}{row}")
    wb.save('output.xlsx')

def sortTime(time,counter):
    if '-' in time:
        num1 = float(time.split('-')[0])
        num2 = float(time.split('-')[1])
        sum = num1 + num2
        sum = sum / 2
        timecode = frameToTimecode(sum)
        createThumbnail(timecode,counter)
    else:
        timecode = frameToTimecode(time)
        createThumbnail(timecode,counter)

def checkValue(df,length):
    df = df[df['Frames to Fix'].str.contains('-')]
    df = df.loc[df['Frames to Fix'].str.split('-').str[0].astype(int) < length]
    return df

def createVideo(timeRange,output):
    startTime = timeRange.split('-')[0]
    endTime = timeRange.split('-')[1]
    command = ['ffmpeg', '-i', 'FROM-ZERO_Demo-REEL_V01-04.mp4',  '-ss', startTime, '-to', endTime, output]
    subprocess.run(command)

workOrder = open(args.xytech, 'r') #Open xytech work order
line1 = ['Producer', 'Operator', 'Job', 'Notes']
export = open('export.csv', 'w', newline='') #create csv file (Enter csv Filename here)
csvwriter = csv.writer(export)
csvwriter.writerow(line1)
row2 = list()

for woCont in workOrder: #iterates by line
    if woCont.startswith('Producer'):
                entry = woCont.split(' ',1)
                row2.append(entry[1] if len(entry) > 1 else "")
    if woCont.startswith('Operator'):
                entry = woCont.split(' ',1)
                row2.append(entry[1] if len(entry) > 1 else "")
    if woCont.startswith('Job'):
                entry = woCont.split(' ',1)
                row2.append(entry[1] if len(entry) > 1 else "")
    if woCont.startswith('Notes:'):
        if len(woCont) < 8:
            woCont = workOrder.readline()
            row2.append(woCont)
        else:
            entry = woCont.split(' ',1)
            row2.append(entry)
    if not woCont.startswith('/'):
        continue
    if woCont.startswith(' '):
        continue
    else:
        xytech += woCont

csvwriter.writerow(row2)
csvwriter.writerow('')
csvwriter.writerow(["Location","Frames to Fix"])
xytechList = xytech.splitlines()
xytechCopy = xytechList
baselight = open(args.baselight, 'r') #Open Baselight File

for blCont in baselight:
    if len(blCont) == 1:    
        break 
    else:
        frameLocation = splitLocation(blCont)
        frames = splitframes(blCont)
        frameList = createFrameList(frames)
        if frameLocation in xytech:
            framerow = []
            if len(frameList) != 0:
                lastnum = int(frameList[0])    
                framestring = '' 
                for i in frameList + [-1]:
                    tempstring = ''    
                    num = int(i) #i as int
                    h = str(i) #i as string
                    if num == -1:
                        if str(lastnum) == framestring:
                            tempstring = framestring
                            lastnum = num
                            framestring = "".join(['',str(lastnum)])
                            writeRow(frameLocation,tempstring)
                        else:
                            tempstring = "".join([framestring,str(lastnum)])
                            lastnum = num
                            framestring = "".join(['',str(lastnum)])
                            writeRow(frameLocation,tempstring)
                    elif num == lastnum:
                        framestring = h
                    elif num == lastnum + 1:   
                        if '-' not in framestring:
                            framestring = "".join([framestring,"-"])
                            lastnum = num    
                        else:
                            lastnum = num
                    else:
                        if str(lastnum) == framestring:
                            tempstring = framestring
                            lastnum = num
                            framestring = "".join(['',str(lastnum)])
                            writeRow(frameLocation,tempstring)
                        else:                
                            tempstring = "".join([framestring,str(lastnum)])
                            lastnum = num
                            framestring = "".join(['',str(lastnum)])
                            writeRow(frameLocation,tempstring)
            else:
                continue                
export.close()
workOrder.close()

for i in xytechCopy:
    i = i.rstrip('\n')
#xytechColl.insert_many(xytechCopy)

if args.clear:
    baselightColl.drop()
    print("Collection Cleared")

video_file_path = args.process
video_length = get_video_length(video_file_path) #seconds floating point
vid_len_frames = int(video_length * 24)

rangedf = pd.read_csv('export.csv',skiprows=3)
exportcsv = rangedf
rangedf = checkValue(rangedf,vid_len_frames)

marks = rangedf.iloc[:,1]
markslist = rangedf.iloc[:,0]

timecodemarks = list()
for item in marks:
    timecodemarks.append(convert_to_timecode(item))
time_series = pd.Series(timecodemarks)

if args.outputXLS:
    xldf = pd.DataFrame()
    xldf['Files found'] = markslist
    xldf['Frame Range'] = marks
    xldf['Timecode'] = None
    xldf['Thumbnail'] = None
    xldf.to_excel('output.xlsx', index = False)
    counter = 2
    for item in marks:
        sortTime(item,counter)
        counter += 1
    wb = openpyxl.load_workbook("output.xlsx")
    ws = wb.active
    for i, value in enumerate(time_series, start = 2):
        ws[f"{'C'}{i}"] = value
    wb.save("output.xlsx")

if args.outputCSV:
    list = exportcsv.iloc[16:]
    list.to_csv('output.csv', index=False)  

i = 1
for item in timecodemarks:
    output_file = f"output_{i}.mp4"
    createVideo(item,output_file)
    i += 1

baselightColl.drop()