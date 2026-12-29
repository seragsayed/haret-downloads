import json, subprocess, urllib.request

PROJECT = 'haret-swim'
BUCKET = 'haret-swim.firebasestorage.app'
RULES = """rules_version = '2';
service firebase.storage {
  match /b/{bucket}/o {
    match /users/{uid}/certificates/{file} {
      allow read: if request.auth != null && request.auth.uid == uid;
      allow write: if request.auth != null && request.auth.uid == uid
        && request.resource.size < 5 * 1024 * 1024
        && request.resource.contentType.matches('image/.*');
    }
    match /{allPaths=**} {
      allow read, write: if false;
    }
  }
}
"""

token = subprocess.check_output(['gcloud', 'auth', 'print-access-token']).decode().strip()
base = 'https://firebaserules.googleapis.com/v1/projects/%s' % PROJECT

def call(url, payload, method):
    data = json.dumps(payload).encode()
    req = urllib.request.Request(url, data=data, method=method,
        headers={'Authorization': 'Bearer ' + token, 'Content-Type': 'application/json'})
    try:
        with urllib.request.urlopen(req) as r:
            return r.status, json.loads(r.read().decode())
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode()

status, body = call(base + '/rulesets', {'source': {'files': [{'name': 'storage.rules', 'content': RULES}]}}, 'POST')
print('create ruleset:', status)
if status != 200:
    print(body); raise SystemExit(1)
ruleset = body['name']
print('ruleset:', ruleset)

release_name = 'firebase.storage/%s' % BUCKET
status, body = call(base + '/releases', {'name': 'projects/%s/releases/%s' % (PROJECT, release_name),
    'rulesetName': ruleset}, 'POST')
print('create release:', status)
if status != 200:
    status, body = call(base + '/releases/' + release_name.replace('/', '%2F'),
        {'release': {'name': 'projects/%s/releases/%s' % (PROJECT, release_name), 'rulesetName': ruleset}}, 'PATCH')
    print('update release:', status)
print(body if isinstance(body, str) else json.dumps(body)[:400])

# verify
req = urllib.request.Request(base + '/releases/' + release_name.replace('/', '%2F'),
    headers={'Authorization': 'Bearer ' + token})
with urllib.request.urlopen(req) as r:
    print('release now:', json.loads(r.read().decode()))
