"""Read QuickTime headers, indexes and contiguous audio ranges from S05."""
import hashlib
import json
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from http.client import HTTPSConnection
from pathlib import Path

ETAGS = {
    2: "3841f858eab05b88332e6c5c8ff6cf39",
    3: "b33a04b23b791da88591d8228181c5b1",
    4: "4e817f4d3507ea2cdf91e638c9010b0c",
    5: "eb7b6b960282c4e5f8b89eeefae476b6-2",
    6: "5e81cb8be1b3f842904588e66ed32c0a-3",
    7: "29352c8848a055e7af3c305141740ed0-3",
    8: "ddce8fa67956b9a14de8f10a00211456-4",
}


def audit(i, root):
    path = f"/PMC13022504.1/41598_2025_27438_MOESM{i}_ESM.mov"
    conn = HTTPSConnection("pmc-oa-opendata.s3.amazonaws.com", timeout=30)

    def read_at(first, end):
        conn.request("GET", path, headers={"Range": f"bytes={first}-{end-1}",
                                          "If-Match": f'"{ETAGS[i]}"'})
        response = conn.getresponse()
        if response.status != 206 or int(response.getheader("Content-Length")) != end-first:
            raise ValueError((path, first, end, response.status))
        return response.read(), int(response.getheader("Content-Range").split("/")[1])

    try:
        # Keep original offsets in a sparse file. No video packets needed.
        with tempfile.NamedTemporaryFile(dir=root, suffix=".mov") as f:
            head, length = read_at(0, 36)
            start = 28 + int.from_bytes(head[28:32], "big")
            if head[32:] != b"mdat" or not 0 < length - start < 1_500_000:
                raise ValueError("Unexpected container")
            f.write(head)
            f.seek(start)
            f.write(read_at(start, length)[0])
            f.flush()
            info = json.loads(subprocess.check_output([
                "ffprobe", "-v", "quiet", "-select_streams", "a", "-show_entries",
                "stream=codec_name,nb_frames:packet=size,pos", "-of", "json", f.name]))
            if not info["streams"]:
                return i, "no audio stream"
            packets = [(int(x["pos"]), int(x["size"])) for x in info["packets"]]
            if len(info["streams"]) != 1 or len(packets) != int(info["streams"][0]["nb_frames"]):
                raise ValueError("Incomplete audio index")
            blocks = []
            for pos, size in packets:
                if blocks and pos == blocks[-1][1]:
                    blocks[-1] = blocks[-1][0], pos + size
                else:
                    blocks.append((pos, pos + size))
            for first, end in blocks:
                f.seek(first)
                f.write(read_at(first, end)[0])
            f.flush()
            payloads = set()
            digest = hashlib.sha256()
            for pos, size in packets:
                f.seek(pos)
                payload = f.read(size)
                payloads.add(payload)
                digest.update(payload)
            raw = subprocess.check_output([
                "ffmpeg", "-v", "error", "-xerror", "-vn", "-probesize", "32", "-analyzeduration", "1", "-i", f.name, "-map", "0:a:0",
                "-f", "f32le", "-"])
            if not raw or len(raw) % 4:
                raise ValueError("No complete PCM samples")
            nonzero = sum(x != 0 for x in memoryview(raw).cast("f"))
            return i, len(packets), len(payloads), len(raw)//4, nonzero, digest.hexdigest()
    finally:
        conn.close()


if __name__ == "__main__":
    print("supplement packets distinct_payloads float_samples nonzero packet_sha256")
    with ThreadPoolExecutor(4) as pool:
        for row in pool.map(lambda i: audit(i, Path(sys.argv[1])), ETAGS):
            print(*row, flush=True)
