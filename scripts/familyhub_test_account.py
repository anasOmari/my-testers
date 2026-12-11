"""Prepare a private account for one explicitly authorized FamilyHub UI tester."""
import argparse
import json
import os
from pathlib import Path
import sys


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    brief = os.environ.get('AUTH_BRIEF', 'briefs/familyhub-authenticated.md')
    providers = {
        'briefs/familyhub-authenticated.md': ('email', 'TEST_ACCOUNT'),
        'briefs/familyhub-login-email.md': ('email', 'TEST_ACCOUNT'),
        'briefs/familyhub-login-email-signup.md': ('email-signup', 'EMAIL_SIGNUP_TEST'),
        'briefs/familyhub-login-google.md': ('google', 'GOOGLE_TEST'),
        'briefs/familyhub-login-apple.md': ('apple', 'APPLE_TEST'),
    }
    if brief not in providers:
        sys.exit('Unsupported private account brief')
    provider, prefix = providers[brief]
    email = os.environ.get(prefix + '_EMAIL', '').strip()
    password = os.environ.get(prefix + '_PASSWORD', '')
    if not email or not password:
        sys.exit('Missing ' + prefix + '_EMAIL or ' + prefix + '_PASSWORD repository secret')
    if args.check:
        personas = []
        for key in ('ANDROID_PERSONAS', 'IOS_PERSONAS', 'WEB_PERSONAS'):
            ids = [item.strip() for item in os.environ.get(key, 'none').split(',')]
            personas.extend(item for item in ids if item and item != 'none')
        if len(personas) != 1 or 'all' in personas or os.environ.get('WEB_PERSONAS', 'none') != 'none':
            sys.exit('Authenticated FamilyHub testing requires exactly one mobile persona')
        if provider == 'apple' and os.environ.get('ANDROID_PERSONAS', 'none') != 'none':
            sys.exit('Apple login requires one iOS tester')
        print('Private ' + provider + ' account configured for one mobile tester')
        return
    output = Path('results/test-account.json')
    output.parent.mkdir(parents=True, exist_ok=True)
    fd = os.open(output, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    with os.fdopen(fd, 'w') as stream:
        json.dump({'provider': provider, 'email': email, 'password': password,
                   'data_prefix': 'QA-' + os.environ.get('GITHUB_RUN_ID', 'local')}, stream)
    print('Private account prepared; values are not printed')


if __name__ == '__main__':
    main()
