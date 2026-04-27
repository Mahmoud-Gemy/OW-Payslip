# run_worker.py

import sys
import os

# (ÇÎÊíÇÑí) ÅÌÈÇÑ ÇáäÙÇã Úáì ÇÓÊÎÏÇã UTF-8 ÚÔÇä ÚáÇãÇÊ ÇáÇÓÊÝåÇã
if sys.platform == "win32":
    sys.stdout.reconfigure(encoding='utf-8')
    sys.stderr.reconfigure(encoding='utf-8')

# ÇáÎØæÉ 1: ÇÓÊÏÚÇÁ ÇáÊØÈíÞ
from App import celery

if __name__ == '__main__':
    # ÇáÎØæÉ 2: ÊÔÛíá ÇáÚÇãá ÈæÖÚ "solo" ÇáãÎÕÕ ááæíäÏæÒ
    # åÐÇ ÇáæÖÚ íáÛí ÇáÍÇÌÉ áÜ eventlet æãÔÇßáå
    celery.worker_main(
        argv=[
            'worker',
            '--loglevel=info',
            '--pool=solo'   # ?? ÇáÊÛííÑ ÇáÓÍÑí åäÇ
        ]
    )