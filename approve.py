import json, subprocess, sys, urllib.request
PROJECT = 'haret-swim'
UID = sys.argv[1]
STATUS = sys.argv[2] if len(sys.argv) > 2 else 'approved'
tok = subprocess.check_output(['gcloud', 'auth', 'print-access-token']).decode().strip()
url = ('https://firestore.googleapis.com/v1/projects/%s/databases/(default)/documents/users/%s'
       '?updateMask.fieldPaths=status' % (PROJECT, UID))
body = json.dumps({'fields': {'status': {'stringValue': STATUS}}}).encode()
req = urllib.request.Request(url, data=body, headers={
    'Authorization': 'Bearer ' + tok, 'Content-Type': 'application/json'}, method='PATCH')
r = urllib.request.urlopen(req)
print('status', r.status, 'uid', UID, '->', STATUS)
