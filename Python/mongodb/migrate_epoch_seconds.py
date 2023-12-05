#!/usr/bin/env python3
"""Convert legacy MongoDB BSON dates to Unix seconds; default is dry-run."""
# Fill in before running. Do not commit credentials.
MONGODB_URI = ""
MONGODB_DATABASE = ""

import argparse
import calendar
from datetime import timezone
import sys


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--apply',action='store_true',help='apply conversions after preflight; omit for dry-run')
    args=parser.parse_args()
    if not MONGODB_URI.strip() or not MONGODB_DATABASE.strip():
        print('Fill in MONGODB_URI and MONGODB_DATABASE at the top of this file.',file=sys.stderr);return 2
    try:
        from pymongo import MongoClient
    except ImportError:
        print('Install Python/mongodb/requirements.txt.',file=sys.stderr);return 2
    client=MongoClient(MONGODB_URI.strip(),tz_aware=True,serverSelectionTimeoutMS=10000)
    collection=client[MONGODB_DATABASE.strip()]['results']
    try:
        query={'$or':[{'time':{'$type':'date'}},{'nextDrawAt':{'$type':'date'}}]}
        count=0
        for item in collection.find(query,{'time':1,'nextDrawAt':1}):
            for field in ('time','nextDrawAt'):
                value=item.get(field)
                if hasattr(value,'microsecond') and value.microsecond:
                    print('Fractional seconds found: no records changed.',file=sys.stderr);return 1
            count+=1
        print(f'{count} documents contain legacy BSON dates.')
        if not args.apply:return 0
        changed=0
        for item in collection.find(query,{'time':1,'nextDrawAt':1}):
            values={};conditions={'_id':item['_id']}
            for field in ('time','nextDrawAt'):
                value=item.get(field)
                if hasattr(value,'microsecond'):
                    if value.microsecond:
                        print('A fractional timestamp appeared; stopping.',file=sys.stderr);return 1
                    conditions[field]=value
                    values[field]=calendar.timegm(value.astimezone(timezone.utc).utctimetuple())
            if values:
                result=collection.update_one(conditions,{'$set':values})
                if result.matched_count != 1:
                    print('A document changed concurrently; stopping. Re-run the dry-run.',file=sys.stderr);return 1
                changed+=1
        print(f'Converted {changed} documents; other fields preserved.')
        return 0
    except Exception:
        print('MongoDB migration failed; check connection, permissions, and server logs.',file=sys.stderr)
        return 1
    finally:client.close()

if __name__=='__main__':sys.exit(main())
