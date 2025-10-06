import argparse
import pandas as pd
import pymongo
from datetime import datetime
import warnings
from pandas.errors import SettingWithCopyWarning
warnings.simplefilter(action='ignore', category=(SettingWithCopyWarning))

parser = argparse.ArgumentParser()

parser.add_argument("-r","--repeatable",action='store_true',help='check for all repeatable')
parser.add_argument("-b","--blocker",action='store_true',help='check for all blockers')
parser.add_argument("-c","--collection",type=str,choices=['Collection1','Collection2','Both'],help='choose collections')
parser.add_argument("--insert",type=str,help='filepath')
parser.add_argument("--find",action='store_true',help='query')
parser.add_argument("--date",type=str,help='date to query')
parser.add_argument("--user",type=str,help='user to query')
parser.add_argument("--select",type=str,choices=['first','middle','last'],help='choose which test case')
parser.add_argument("--export", action='store_true',help='export report to csv')
parser.add_argument("--clear",action='store_true',help='clear collection')

args = parser.parse_args()

myclient = pymongo.MongoClient("mongodb://localhost:27017/")
proj2DB = myclient["mydatabase"]

def input(file, coll_Name):
    df = pd.read_csv(file)
    dict = df.to_dict(orient="records")
    myColl = proj2DB[coll_Name]
    myColl.insert_many(dict)
    print('File inserted')

def clean(df):
    df = df.fillna('N/A',inplace=False)
    df.drop('_id', axis=1, inplace=True)
    return(df)

def check_date(date):
    year = date.split('/')[-1]
    if len(year) == 4:
        short_year = year[0] + year[-1]
        date_part = date.rsplit('/',1)[0]
        short_date = (date_part + '/' + short_year)
        return(short_date,date)
    elif len(year) == 2:
        date_part = date.rsplit('/',1)[0]
        finalyear = (year[0] + '02' + year[1])
        long_date = (date_part +'/'+  finalyear) ; print(long_date)
        return(date,long_date)
    else:
        return('N/A')

def list(df):
    df = clean(df)
    if args.user == 'Kevin Chaja':
        df = df[(df['Test Owner'].str.contains('Kevin Chaja')) | (df['Blocker?'].str.contains('Kevin Chaja'))]
    elif args.user:
        df = df[df['Test Owner'].str.contains(args.user)]
    if args.repeatable:
        df = df[(df['Repeatable?'].str.contains('yes')) | (df['Repeatable?'].str.contains('Yes')) | (df['Repeatable?'].str.contains('y')) | (df['Repeatable?'].str.contains('Y'))]
    if args.blocker:
        df = df[(df['Blocker?'].str.contains('yes')) | (df['Blocker?'].str.contains('Yes')) | (df['Blocker?'].str.contains('y')) | (df['Blocker?'].str.contains('Y'))]
    if args.date:
        short_date,long_date = check_date(args.date)
        df = df[((df['Build #'].str.contains(short_date) ) | (df['Build #'].str.contains(long_date)))]
    if args.select:
        if args.select == 'first':
            print(df.iloc[0])
        if args.select == 'middle':
            print(df.iloc[len(df)//2])
        if args.select == 'last':
            print(df.iloc[-1])
    else:
        df = df.drop_duplicates(['Test Case','Expected Result','Actual Result'])
        print(df)
    if args.export:
        df = df.drop_duplicates(['Test Case','Expected Result','Actual Result'])
        df.to_csv('export.csv', index=False)

if args.insert:
    path = args.insert
    with open(path,errors='ignore') as file:
        input(file,args.collection)
if args.find:
    coll_Name = args.collection
    if coll_Name == 'Both':
        coll1 = proj2DB["Collection1"]
        coll2 = proj2DB["Collection2"]
        data1 = coll1.find()
        data2 = coll2.find()
        df1 = pd.DataFrame(data1)
        df2 = pd.DataFrame(data2)
        df = pd.concat([df1,df2])
        list(df)
    elif coll_Name == 'Collection1':
        coll = proj2DB["Collection1"]
        data = coll.find()
        df = pd.DataFrame(data)
        list(df)
    elif coll_Name == 'Collection2':
        coll = proj2DB["Collection2"]
        data = coll.find()
        df = pd.DataFrame(data)
        list(df)
if args.clear:
    coll_to_clear = args.collection
    myColl = proj2DB[coll_to_clear]
    myColl.drop()
    print("Collection Cleared")
