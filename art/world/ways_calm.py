# Where every calm flight goes. Read by glide.py. A place rests where it always did: rest = (place, azimuth, elevation, lens).
# The measure is the flight from Home to DOOMSDAY: things slide past at .22 picture widths a second (.40 for the closer ones), it turns 23 degrees a second on average and 46 at most, and changes direction once.
# Every way in opens high and wide, with the whole place in view, and comes down in one sweep. Every way out climbs until the whole place shows once more.
WAYS = {
    "claudhino": {"rest": ((.5, 1.2, 43.4), .605, 3.914, 25.),
        # high over the gorge with the bridge lamps, the quay town and the unbuilt tower in one picture; then down along the water to the lookout
        "in": dict(sec=9.6, via=[(-50, -238, 102), (-53, -197, 86), (-43, -156, 70), (-28, -118, 58), (-15, -82, 50), (-5.6, -46, 45.4), (-1.2, -18, 43.8)], look=[(0., 60, -17), (.22, 43, -15), (.5, 21, -9), (.76, 6, -1)], lens=((0, 23), (.8, 24))),
        # wide to the left of the tower and up round it: first the snowy peak behind it, then the falls and the lit terraces
        # then straight up beside it and into the cloud (joins.py, clouds)
        "out": dict(sec=11.6, via=[(-1.6, 27, 45), (-9, 68, 51), (-20, 115, 62), (-30, 163, 78), (-34, 208, 98), (-33, 246, 122), (-28, 272, 152), (-22, 290, 187), (-17, 303, 226)], look=[(.17, 8, 6), (.38, 25, 7), (.58, 42, 5), (.76, 56, 6), (.9, 60, 13), (1., 60, 18)], lens=((.4, 24), (1, 23)))},
    "gambit": {"rest": ((-6.38, -16., 304.), 6., -11., 19.),
        # the red castle rises out of gold cloud, and the camera draws back and up until all five stand in the sea of cloud and the council table slides in below
        "in": dict(sec=10.8, via=[(8, 226, 196), (6, 215, 226), (0, 198, 252), (-13, 171, 271), (-24, 134, 287), (-24, 98, 299.5), (-18, 62, 308), (-12, 27, 310.5), (-8, 2, 308)], look=[(0., 60, 18), (.2, 61, 16), (.48, 46, 3), (.73, 24, -4)], lens=((0, 23), (.5, 23), (.9, 19.6))),
        # down to the council table, with the sun and the castles behind it, and into the wooden city that stands there: the last second is the first one of Jane's way in, made small
        "out": dict(sec=12.8, onto=dict(place="jane", at=(1.42, .636, 296.45), turn=21.5, scale=1 / 330., hold=150), keys=[(2.4, 14.8, -160, 22), (4.4, 8.9, -169, 21), (6.2, 4.3, -176, 20.5), (7.9, 1.75, -176, 20), (9.2, .68, -173, 19), (10.3, .22, -171, 18)],
                    look=[(2.4, 11, -14, 19.4), (4.4, 12, -16, 20), (6.2, 9, -16.5, 20.5), (7.9, 7.5, -14.5, 21), (9.2, 8.5, -12, 21), (10.3, 9.5, -10.5, 21)],
                    # from the mountain pass into a thing a hand could hold: near and far go soft, until the wood turns real
                    focus=[(0, 20, 64), (4.6, 8.5, 40), (7., 3., 9), (9.2, 1.2, 4), (10.4, .85, 3.2), (11.2, .8, 4), (12., .72, 14), (12.8, .64, 48)])},
    "jane": {"rest": ((3., 8., 14.3), -4., -2.8, 26.),
        # the whole town by lantern light under the moon, then down its canal; the first bridge hides the lanterns on the water until the camera rises over it
        "in": dict(sec=10.2, via=[(-88, -178, 80), (-66, -150, 60), (-41, -118, 39), (-20, -85, 22.4), (-8, -56, 11.4), (-2.4, -32, 7.6), (.3, -13, 9.6), (1.9, -1, 12.6)], look=[(0., 31, -10), (.28, 23, -9.5), (.6, 8, -4), (.84, 0, .5)], lens=((0, 21), (.35, 21.5), (.9, 24)), quick=((0, 1.25), (.4, 1.15), (.66, .8), (1, .7))),
        # after the floating lanterns through one arch, then up beside the pavilion to the moon over the lake
        # then over the gate and down to the lake on the moon's own path, until it closes over the picture (joins.py, dive)
        "out": dict(sec=14., via=[(3.2, 26, 10.4), (2.4, 50, 6.8), (0, 76, 6.3), (-4.2, 101, 11.4), (-10.6, 127, 21.4), (-19, 155, 31), (-27, 183, 38.5), (-32, 212, 41), (-33, 243, 37), (-31, 273, 27), (-28, 300, 15.2), (-25.6, 322, 6.2), (-24, 338, 2.), (-23, 351, .7), (-22.2, 360, .46), (-21.6, 369, .4)], look=[(.14, 1, -2), (.3, -6, 3), (.47, 9, 1), (.62, 20, -4), (.78, 12, -9), (.92, 5, -4), (1., 4, -1)], lens=((.4, 23.5), (1, 23)), quick=((0, .8), (.28, .85), (.5, 1.1), (.8, 1.05), (.93, .7), (1, .5)))},
    "cysense": {"rest": ((.45, -12., 8.5), -1.6, -7.2, 20.8),
        # over the gorge: the falls, the red bridge, the lamps along the cliff and the whole valley; then between two cedars into the old road and up it to the post
        # up out of the tarn below the falls: past the gate in the water and the hall in the cliff, until the red bridge, the lamps along the path and the whole valley lie there; then between two cedars into the old road
        "in": dict(sec=13.6, via=[(46, -66, -44.42), (47.6, -68.6, -43.2), (49.6, -72.6, -36), (51.2, -77.4, -22), (51.6, -82, -5), (49.8, -85, 9), (45, -84.4, 17.4), (37.4, -79.4, 20), (28.4, -71.6, 17.8), (18.4, -65, 13), (10.4, -56, 10), (6.7, -44, 8.5), (3.6, -33, 7.7), (1.2, -22, 7.9)], look=[(0., -31.6, 14), (.1, -31.6, 14), (.3, -30, 2), (.46, -24, -9), (.6, -34, -12), (.72, -50, -10), (.84, -22, -6), (.93, -10, -3)], lens=((0, 21), (.9, 21))),
        # over the red bridge and along the cliff by the lamps, into the tunnel at its end: on the other side it is winter (joins.py, tunnel)
        "out": dict(sec=10.2, via=[(2.2, -6.4, 9.7), (6.6, 1.2, 11.4), (12.4, 8.6, 12.6), (17.6, 16.4, 12.8), (20.4, 24, 12.6), (25.2, 30.4, 12.4), (30.8, 35.8, 12.2), (34.6, 40.2, 12.15), (35.6, 44.6, 12.3), (34.5, 51, 12.95), (33.2, 57.6, 13.7), (31.95, 64.25, 14.6)], look=[(.14, 22, -10), (.34, 36, -9), (.5, 38, -6), (.62, 26, -1), (.7, 6, 4), (.78, -9, 6.4), (1., -10.5, 6.5)], lens=((.3, 21.5), (1, 22)))},
    "futures": {"rest": ((0., 0., 5.), 0., 3., 25.5),
        # from the rim: gate, lake, the ninety stones, the peak and the aurora in the first picture, and never out of sight again; down the snow and through the gate
        "in": dict(sec=9.6, via=[(94, -34, 76), (76, -24, 60), (56, -10, 38.5), (38, 2.6, 21), (24.6, 9.4, 9.6), (13.2, 10.2, 4.7), (4.8, 5.2, 4.2)], look=[(0., -17, -5), (.3, -22, -8), (.58, -33, -7), (.82, -30, 0)], lens=((0, 20.5), (.5, 22.5), (.9, 25)), quick=((0, 1.05), (.6, 1.1), (.86, .8), (1, .85))),
        # after the floating lanterns to the foot of the ninety stones, then a climbing turn along them and over the last into the aurora
        "out": dict(sec=10.4, via=[(-3, 16, 4.), (-8.4, 37, 3.9), (-9., 58, 5.4), (-3.6, 77, 9.4), (7, 93, 16), (22, 108, 25.5), (40, 119, 38), (57, 126, 54), (70, 131, 74)], look=[(.15, -13, 2), (.3, -5, 5), (.44, 1, 10), (.57, 7, 20), (.69, 13, 33), (.8, 17, 43), (1., 22, 46)], lens=((.3, 24.5), (.8, 23), (1, 23)), share=dict(place="more", hold=104, turn=1.3, swing=-56.))},
    "more": {"rest": ((0., 0., 45.), 0., -15.5, 19.5),
        # round the whole garden from the west, always looking in: irises, chessboard, red gate and falls; then back into the bamboo
        "in": dict(sec=12.4, via=[(-104, 196, 104), (-99, 172, 82), (-91, 142, 65), (-82, 109, 56), (-67, 78, 51.5), (-47, 53, 49), (-26, 37, 47), (-9.6, 25, 45.4), (-2.2, 14, 44.5), (-.4, 5.6, 44.5)], look=[(0., 74, 47), (.1, 86, 40), (.24, 101, 8), (.36, 101, -23), (.5, 80, -26), (.72, 40, -23), (.9, 9, -18)], lens=((0, 23), (.5, 21), (.9, 19.8))),
        # down over the board and through the red gate, up the river between the cherries
        "out": dict(sec=12.2, via=[(-2.6, 15, 41.5), (-6.6, 41, 29), (-10, 69, 18), (-11, 98, 12.6), (-12.4, 128, 10.6), (-15.2, 153, 12.4), (-18.2, 174, 17), (-19.6, 192, 21)], look=[(.2, -7, -22), (.42, -3, -9), (.65, -5, 3), (1., -4, 2)], lens=((.4, 21), (1, 21.6)), quick=((0, .9), (.4, .95), (.7, .85), (.88, .55), (1, .25)), focus=[(0, 60, 64), (9.4, 40, 40), (10.8, 8, 5), (12., 5.4, 1.4)])},
    "about": {"rest": ((0., 0., 2.9), 0., 1.7, 24.),
        # over the blossoming village with the lake and the mountain before it, down to the water, through the gate to the cherry
        "in": dict(sec=10.2, via=[(-74, -236, 44), (-56, -205, 33), (-36, -174, 21.5), (-17.5, -143, 11.4), (-6, -111, 6.2), (-2, -78, 4.7), (-1.2, -44, 3.8), (-.4, -15, 3.)], look=[(0., 44, -11), (.24, 36, -9), (.52, 14, -3), (.74, -1, .5)], lens=((0, 22.5), (.9, 23)), quick=((0, 1.15), (.5, 1.1), (1, .85)))},
}

# What you follow. Each flight has a guide of its own, and it flies across the weather between two places: the way out ends and the next way in begins with it at the same spot in the picture (GD_HAND in part_guide.py).
# keys: (seconds, x, y, metres), where in the picture it is and how far ahead. start and end: (place in the world, second, second): it sets out from there, or ends there, between those two moments.
GUIDES = {
    "claudhino": {"in": dict(of=8.6, kind="ember", keys=[(1.6, .45, .47, 10), (3.2, .38, .5, 9.5), (4.8, .52, .5, 9.5), (6., .62, .42, 11), (7., .69, .3, 22), (8.6, .74, .16, 60)], dim=(6.6, 8.)),
        "out": dict(of=8.4, kind="plane", lit=(120, "#ffe6c2"), keys=[(0., -.3, .85, 3.), (.5, -.16, .76, 3.4), (1.4, .2, .6, 6.8), (2.4, .33, .5, 9.6), (3.8, .36, .43, 10.6), (5.3, .23, .42, 10.4), (6.6, .25, .41, 10.4)])},
    "gambit": {"in": dict(of=8.4, kind="plane", keys=[(1.5, .6, .4, 10), (3., .7, .37, 10), (4.4, .7, .36, 10.5), (5.7, .66, .44, 11), (8.4, .6, .6, 14)], end=((.2, -4.35, 295.66), 5.8, 7.7), stay=True),
        # one leaf off the council's maple; it sinks with the camera, and is the only thing that stays as it was when the wood turns into the city
        "out": dict(of=12.8, kind="leaf", start=((9.4, .6, 303.4), .5, 2.8), grow=(.3, .8), keys=[(0., .9, .4, 14), (1.8, .72, .4, 9.4), (3.4, .6, .4, 7.6), (5., .5, .44, 5.), (6.6, .46, .47, 2.4), (8.2, .43, .45, .9), (9.4, .41, .43, .34)], scaled=True, near=.2 / 10.5, over=(2.5, [(1.8, .5, .4, 9.6), (3.4, .56, .44, 9.2), (5., .47, .48, 8.6)]), alone=(6.6, 5.))},
    "jane": {"in": dict(of=10.2, kind="leaf", phase=10.3, alone=(.9, 2.6), lit=(110, "#ffc890"), keys=[(1.8, .5, .4, 9.6), (3.4, .56, .44, 9.2), (5., .47, .48, 8.6), (6.2, .4, .45, 8.6), (7.4, .26, .6, 9), (8.4, .1, 1.25, 9.), (9.2, .1, 1.5, 9.)]),
        "out": dict(of=8.8, kind="lantern", start=((-1., 44., .28), .9, 3.3), wait=True, keys=[(0., .45, .9, 30), (2., .45, .7, 16), (3.4, .43, .56, 11), (5., .5, .46, 10.4), (6.8, .45, .42, 10.4)])},
    "more": {"in": dict(of=8.8, kind="wind", snow=(.75, 0.), keys=[(1.8, .52, .5, 10), (3.6, .46, .55, 10), (5.2, .4, .5, 10.5), (6.3, .24, .42, 12), (7.4, -.25, .36, 14), (8.8, -.5, .36, 14)]),
        "out": dict(of=8.6, kind="crane", start=((3.3, 4.72, 42.47), .5, 2.5), size=.52, grow=(.4, 2.6, .8), still=(.15, .9), near=.48, wait=True, keys=[(0., .8, .7, 6), (1.6, .68, .5, 4.6), (3., .58, .44, 4.6), (4.6, .5, .42, 4.8), (6.4, .45, .45, 5.)])},
    "about": {"in": dict(of=9, kind="crane", size=.52, near=.48, end=((3.1, 12.5, .74), 6.4, 8.5), rests=(7.9, 8.7), stay=True, keys=[(1.8, .36, .43, 4.8), (3.8, .54, .44, 4.8), (5.6, .6, .46, 5.6), (7., .64, .56, 9), (9.2, .66, .7, 12)])},
    "futures": {"in": dict(of=8.4, kind="umbrella", lit=(34, "#ffd2b0"), keys=[(1.8, .33, .46, 10), (3.4, .3, .5, 10), (4.8, .38, .46, 10.5), (5.8, .36, .34, 12), (7., -.3, .02, 18), (8.4, -.6, -.2, 20)]),
        "out": dict(of=8, kind="wind", snow=(1., .75), keys=[(0., -.5, .75, 5), (.6, -.25, .7, 6), (2., .33, .55, 9), (3.8, .5, .46, 10), (5.8, .45, .42, 10.5)])},
    # it sets itself down on the wet road, among the ruts full of sky; the umbrella comes out of the barrel by the notice board
    "cysense": {"in": dict(of=10.6, kind="lantern", end=((.45, -3.2, 5.34), 7.2, 9.9), stay=True, keys=[(1.8, .5, .42, 10), (3.4, .45, .45, 9.5), (4.8, .5, .5, 8), (6.2, .52, .46, 9), (10.6, .5, .6, 9)]),
        "out": dict(of=8.2, kind="umbrella", lit=(40, "#ffc89a"), start=((2.02, -3.55, 6.25), .5, 2.5), grow=(.25, 1.3), keys=[(0., .62, .7, 9), (1.7, .55, .48, 8.4), (3.1, .5, .45, 9.4), (4.7, .43, .44, 10), (6.3, .43, .43, 10.5)])},
}
# How each place turns into the next (joins.py). long: frames it takes; a: for how many of them the first place goes on; b: the frame at which the second begins to move; turn: when the picture is mostly the second one
JOINS = {
    "intro-claudhino": dict(kind="burn", long=104, a=104, b=0, turn=58),
    "claudhino-gambit": dict(kind="clouds", long=228, a=150, b=108, turn=142),
    "gambit-jane": dict(kind="model", long=150, a=150, b=0, turn=84),
    "jane-cysense": dict(kind="dive", long=176, a=62, b=108, turn=84, under=118, down=20),
    "cysense-futures": dict(kind="tunnel", long=236, a=186, b=106, turn=178),
    "futures-more": dict(kind="sky", long=104, a=104, b=0, turn=56),
    "more-about": dict(kind="blossom", long=112, a=64, b=48, turn=57),
}
