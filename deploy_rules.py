import json, subprocess, urllib.request

PROJECT = 'haret-swim'
SRC = 'https://raw.githubusercontent.com/seragsayed/haret-downloads/main/firestore.rules'

def token():
    return subprocess.check_output(['gcloud','auth','print-access-token']).decode().strip()

def call(method, url, body, tok):
    req = urllib.request.Request(url, data=json.dumps(body).encode(),
                                 headers={'Authorization': 'Bearer ' + tok,
                                          'Content-Type': 'application/json'},
                                 method=method)
    with urllib.request.urlopen(req) as r:
        return json.loads(r.read().decode())

rules = urllib.request.urlopen(SRC).read().decode()
print('rules chars', len(rules))
tok = token()
rs = call('POST', 'https://firebaserules.googleapis.com/v1/projects/%s/rulesets' % PROJECT,
          {'source': {'files': [{'name': 'firestore.rules', 'content': rules}]}}, tok)
name = rs['name']
print('ruleset', name)
rel = call('PATCH', 'https://firebaserules.googleapis.com/v1/projects/%s/releases/cloud.firestore' % PROJECT,
           {'release': {'name': 'projects/%s/releases/cloud.firestore' % PROJECT, 'rulesetName': name}}, tok)
print('released', rel.get('name'), rel.get('rulesetName'))
