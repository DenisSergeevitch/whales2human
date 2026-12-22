"""Read the author's acoustic boxes, not behavioral times; run with a local copy of the cited PDF.
Usage: python3 -I -B figure_clock.py /path/to/Viethen.pdf  (PyMuPDF; no image files written)
"""
import argparse
import hashlib
import itertools
import json
from pathlib import Path

HASH='30b28e21b0a1d5304ec98ef8bddb8cfc38fc3ba1f5cfa836afff9a1eec72751c'

def contiguous(numbers):
    return [list(g) for _,g in itertools.groupby(numbers,key=lambda x,k=itertools.count():x-next(k))]

def read_figure(path):
    import fitz
    if hashlib.sha256(path.read_bytes()).hexdigest()!=HASH: raise ValueError('Unrecognized published PDF; refusing to read different coordinates.')
    with fitz.open(path) as doc:
        page=doc[23]
        if '20230519_GX011654_5C_caroline_delphine' not in page.get_text(): raise ValueError('focal figure caption missing')
        images=sorted(page.get_images(),key=lambda item:page.get_image_rects(item[0])[0].y0)
        assert len(doc)==36 and [(i[2],i[3]) for i in images]==[(1157,599),(1203,450)]
        pm=fitz.Pixmap(doc,images[0][0]); pixels=pm.samples
    w=pm.width
    assert pm.n==3 and pm.stride==w*3
    def rgb(x,y):
        i=3*(y*w+x);return tuple(pixels[i:i+3])
    # Upper panel's six human-read x ticks are 20,30,...,70 seconds. Lower panel has no separate behavior clock.
    tick_groups=contiguous(x for x in range(75,1111) if max(rgb(x,567))<195)
    ticks=[(g[0]+g[-1])/2 for g in tick_groups]
    assert ticks==[136.5,321.5,506.5,691.5,876.5,1061.5]
    def seconds(x): return 20+(x-ticks[0])/((ticks[-1]-ticks[0])/50)
    def frame(color):
        edges=contiguous(x for x in range(w) if sum(rgb(x,y)==color for y in range(20,565))>38)
        assert all(len(e)==2 for e in edges) and len(edges)%2==0
        return [(left[0],right[-1]) for left,right in zip(edges[::2],edges[1::2])]
    red=frame((255,0,0));green=frame((0,176,80))
    assert len(red)==6 and len(green)==9
    # Published central gap: no boxes, three strong waveform packets. Capture only that part; not a new speaker label.
    def strong(x):
        for y in range(30,300):
            r,g,b=rgb(x,y)
            if b-g>20 and g-r>25:return True
        return False
    cut=range(green[4][1]+1,red[5][0]); clusters=[]
    for x in (x for x in cut if strong(x)):
        if not clusters or x-clusters[-1][-1]>20:clusters.append([])
        clusters[-1].append(x)
    assert len(clusters)==3
    unknown=[(c[0],c[-1]) for c in clusters]
    rectsec=lambda box:[round(seconds(z),2) for z in box]
    end=sorted(b for _,b in red+green+unknown)
    # One extra pixel on each edge guards round-off/printed line thickness, not an estimate of annotation error.
    # The left edge of the first call is a deliberately EARLY reference even when its actual last click is later.
    delay=lambda x:round((x+1-(red[0][0]-1))/18.5,2)
    # There are seven published instances of the nine-click motif. At most the
    # packets already started by a contact deadline could have started before
    # first touch. No acoustic identity is assigned to any individual packet.
    all_boxes=red+green+unknown
    possible_early=[sum(lo-1<=red[i][1]+1 for lo,hi in all_boxes) for i in (1,2,3)]
    motif_after=[max(0,7-e) for e in possible_early]
    assert possible_early==[4,6,8] and motif_after==[3,1,0]
    # Minimum possible gaps between starts of late green annotations and the
    # last red end, not a reconstruction of every sound in the sea.
    late_C=[round((lo-1-(red[-1][1]+1))/18.5,2) for lo,hi in green if lo>red[-1][1]]
    assert len(late_C)==4 and sum(v>5 for v in late_C)==3 and sum(v>15 for v in late_C)==2
    # Six distinct calls at one type of contact and up to three uncredited
    # among all calls. At least three have named packets. In an ordering of
    # 15 named packet ends, one of these three ends no later than end #13.
    # Include one pixel at either edge for every strict 'begins after'.
    named_ends=sorted(hi for lo,hi in red+green)
    end13=named_ends[-3]
    assert end13==green[6][1]
    after6G=[k for k,(lo,hi) in enumerate(green,1) if lo-1>end13+1]
    afterD=[k for k,(lo,hi) in enumerate(green,1) if lo-1>red[-1][1]+1]
    assert after6G==[8,9] and afterD==[6,7,8,9]
    return {'author_D_boxes_plot_seconds':[rectsec(r)for r in red],
            'author_C_boxes_plot_seconds':[rectsec(r)for r in green],
            'unboxed_central_packets_plot_seconds':[rectsec(r)for r in unknown],
            'first_acoustic_switch_box_only_seconds':[round((green[0][0]-1-(red[0][1]+1))/18.5,2),round((green[0][1]+1-(red[0][0]-1))/18.5,2)],
            'contact_max_elapsed_seconds_if_labels_qualify':{'at_least_5_distinct_D_in_contact':delay(red[1][1]),'at_least_4':delay(red[2][1]),'at_least_3':delay(red[3][1]),'ten_distinct_in_contact_no_speaker_constraint':delay(end[8]),'six_distinct_in_contact_no_speaker_constraint':delay(end[12])},
            'possible_packet_starts_by_end_of_D_2_3_4':possible_early,
            'nine_click_starts_definitely_after_first_touch_if_deadline_D_2_3_4':motif_after,
            'min_elapsed_since_last_red_end_for_final_four_green_onsets_s':late_C,
            'Caroline_calls_definitely_after_an_earlier_genital_contact':{'six_distinct_G_at_most_three_unassigned':after6G,'if_at_least_one_G_coda_assigned_to_D':afterD,'latest_named_end_for_three_of_fifteen_s':round(seconds(end13),2)},
            'movement_onset_on_recording':None,'measured_first_touch_on_recording':None}

if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('pdf',type=Path);print(json.dumps(read_figure(ap.parse_args().pdf),indent=2))
