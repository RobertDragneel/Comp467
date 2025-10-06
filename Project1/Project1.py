import csv

xytech = "" 
frameLocation = ""
frames = ""
path = ""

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
     
workOrder = open('Xytech_fall2024.txt', 'r') #Enter work order Filename here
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
baselight = open('Baselight_export_fall2024.txt', 'r') #Enter Baselight Filename here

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
            