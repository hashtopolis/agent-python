import logging
from time import sleep

import requests
import sys
import os
import subprocess

from htpclient.initialize import Initialize
from htpclient.session import Session


class Download:
    @staticmethod
    def download(url, output, no_header=False):
        try:
            session = Session().s

            # Check header
            if not no_header:
                head = session.head(url, allow_redirects=True)
                if not head.ok:
                    logging.error("File download header reported wrong status code: " + str(head.status_code))
                    return False

            with open(output, "wb") as file:
                response = session.get(url, stream=True)
                total_length = response.headers.get('Content-Length')

                if total_length is None:  # no content length header
                    file.write(response.content)
                else:
                    dl = 0
                    total_length = int(total_length)
                    for data in response.iter_content(chunk_size=4096):
                        dl += len(data)
                        file.write(data)
                        done = int(50 * dl / total_length)
                        sys.stdout.write("\rDownloading: [%s%s]" % ('=' * done, ' ' * (50 - done)))
                        sys.stdout.flush()
            sys.stdout.write("\n")
            return True
        except requests.exceptions.ConnectionError as e:
            logging.error("Download error: " + str(e))
            sleep(30)
            return False

    @staticmethod
    def rsync(remote_path, local_path):
        logging.info('getting file "%s" via rsync' % os.path.basename(str(local_path)))
        subprocess.run(['rsync', '-avzP', '--partial', str(remote_path), str(local_path)])
