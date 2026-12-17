"""Small OpenCV boundary used by geometry and colour compilation."""

import cv2
import numpy as np


def rgb_to_lab(rgb):
    return cv2.cvtColor(np.asarray(rgb, dtype=np.float32), cv2.COLOR_RGB2LAB)


def lab_to_rgb(lab):
    return cv2.cvtColor(np.asarray(lab, dtype=np.float32), cv2.COLOR_LAB2RGB)


def approx_poly_dp(points, epsilon, closed=True):
    return (
        cv2.approxPolyDP(np.asarray(points, np.float32), epsilon, closed)
        .reshape(-1, 2)
        .tolist()
    )


def extract_outer_with_holes(mask, simplify_eps=0.6):
    contours, hierarchy = cv2.findContours(
        np.asarray(mask, np.uint8), cv2.RETR_CCOMP, cv2.CHAIN_APPROX_SIMPLE
    )
    if hierarchy is None:
        return []
    result = []
    for i, contour in enumerate(contours):
        if hierarchy[0, i, 3] != -1:
            continue
        outer = (
            contour.reshape(-1, 2).tolist()
            if simplify_eps is None
            else approx_poly_dp(contour, simplify_eps)
        )
        holes = []
        child = hierarchy[0, i, 2]
        while child != -1:
            holes.append(
                contours[child].reshape(-1, 2).tolist()
                if simplify_eps is None
                else approx_poly_dp(contours[child], simplify_eps)
            )
            child = hierarchy[0, child, 0]
        result.append((outer, holes))
    return result


def distance_transform_l2(mask):
    return cv2.distanceTransform(np.asarray(mask, dtype=np.uint8), cv2.DIST_L2, 5)
