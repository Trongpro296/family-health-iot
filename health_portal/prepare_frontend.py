"""Validate/freeze a React build without DB, credentials, server or MQTT access."""
import argparse
import json
from pathlib import Path
from static_frontend import StaticFrontend,BuildError,freeze_release

if __name__ == '__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--dist-dir',type=Path)
    args=parser.parse_args()
    try:
        release=freeze_release(args.dist_dir)
        build=StaticFrontend('react',release)
        print(json.dumps({'frontend':'react','build_id':build.build_id,'release':str(release),
                          'assets':len(build.hashes),'database_accessed':False}))
    except (BuildError,OSError):
        print(json.dumps({'error':'invalid_or_incomplete_react_release','database_accessed':False}))
        raise SystemExit(1)
