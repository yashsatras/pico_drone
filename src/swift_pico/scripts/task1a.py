


import cv2
import argparse
import numpy as np
import os


parser = argparse.ArgumentParser()
parser.add_argument("--image", required=True)
args = parser.parse_args()


# PIPELINE 1

image = cv2.imread(args.image)

dictionary = cv2.aruco.getPredefinedDictionary(
    cv2.aruco.DICT_4X4_250
)

parameters = cv2.aruco.DetectorParameters_create()

corners, ids, rejected = cv2.aruco.detectMarkers(
    image,
    dictionary,
    parameters=parameters
)



detected_ids = sorted(ids.flatten().tolist())

# with open("detected_ids.txt", "w") as file:
#     file.write(f"Detected marker IDs: {detected_ids}\n")


# PIPELINE 2

height, width = image.shape[:2]

image_center = np.array(
    [width / 2, height / 2],
    dtype=np.float32
)



markers = []

for marker in corners:

    points = marker[0]

    marker_center = np.mean(points, axis=0)

    distance = np.linalg.norm(
        marker_center - image_center
    )

    markers.append(
        (marker_center, points, distance)
    )



markers = sorted(
    markers,
    key=lambda x: x[2],
    reverse=True
)[:4]



arena_points = []

for marker_center, points, distance in markers:

    inner_corner = min(
        points,
        key=lambda point:
        np.linalg.norm(point - image_center)
    )

    arena_points.append(inner_corner)


arena_points = np.array(
    arena_points,
    dtype=np.float32
)



ordered_points = np.zeros(
    (4, 2),
    dtype=np.float32
)

point_sum = arena_points.sum(axis=1)

point_difference = (
    arena_points[:, 1] -
    arena_points[:, 0]
)

ordered_points[0] = arena_points[
    np.argmin(point_sum)
]

ordered_points[1] = arena_points[
    np.argmin(point_difference)
]

ordered_points[2] = arena_points[
    np.argmax(point_sum)
]

ordered_points[3] = arena_points[
    np.argmax(point_difference)
]



destination_points = np.array([
    [0,   0],
    [899, 0],
    [899, 899],
    [0,   899]
], dtype=np.float32)



transform_matrix = cv2.getPerspectiveTransform(
    ordered_points,
    destination_points
)



arena = cv2.warpPerspective(
    image,
    transform_matrix,
    (900, 900)
)



# cv2.imwrite(
#     "arena_transformed.jpg",
#     arena
# )

# PIPELINE 3

gray = cv2.cvtColor(
    arena,
    cv2.COLOR_BGR2GRAY
)

_, grid_mask = cv2.threshold(
    gray,
    150,
    255,
    cv2.THRESH_BINARY
)

kernel = np.ones((3, 3), np.uint8)

grid_mask = cv2.morphologyEx(
    grid_mask,
    cv2.MORPH_OPEN,
    kernel
)



vertical_score = np.sum(
    grid_mask > 0,
    axis=0
)

horizontal_score = np.sum(
    grid_mask > 0,
    axis=1
)


vertical_score = np.convolve(
    vertical_score,
    np.ones(9) / 9,
    mode="same"
)

horizontal_score = np.convolve(
    horizontal_score,
    np.ones(9) / 9,
    mode="same"
)



def find_peaks(values, threshold, minimum_distance):

    peaks = []

    for i in range(1, len(values) - 1):

        if values[i] < threshold:
            continue

        if (
            values[i] >= values[i - 1]
            and
            values[i] >= values[i + 1]
        ):

            if not peaks:

                peaks.append(i)

            elif i - peaks[-1] >= minimum_distance:

                peaks.append(i)

            elif values[i] > values[peaks[-1]]:

                peaks[-1] = i

    return peaks


vertical_detected = find_peaks(
    vertical_score,
    threshold=120,
    minimum_distance=40
)

horizontal_detected = find_peaks(
    horizontal_score,
    threshold=120,
    minimum_distance=40
)



def estimate_spacing(points):

    if len(points) < 2:
        return None

    differences = np.diff(points)

    differences = differences[
        (differences > 40) &
        (differences < 120)
    ]

    if len(differences) == 0:
        return None

    return float(np.median(differences))


vertical_spacing = estimate_spacing(
    vertical_detected
)

horizontal_spacing = estimate_spacing(
    horizontal_detected
)



def complete_grid(
    detected,
    spacing,
    image_size
):

    if not detected or spacing is None:
        return detected

    start = detected[0]
    end = detected[-1]

    intervals = round(
        (end - start) / spacing
    )

    if intervals <= 0:
        return detected

    spacing = (
        (end - start) /
        intervals
    )

    grid_lines = []

    for i in range(intervals + 1):

        position = round(
            start + i * spacing
        )

        if (
            position >= 0
            and
            position < image_size
        ):

            grid_lines.append(position)

    return grid_lines


vertical_lines = complete_grid(
    vertical_detected,
    vertical_spacing,
    arena.shape[1]
)

horizontal_lines = complete_grid(
    horizontal_detected,
    horizontal_spacing,
    arena.shape[0]
)



vertical_lines = [
    x for x in vertical_lines
    if x > 5 and x < arena.shape[1] - 6
]

horizontal_lines = [
    y for y in horizontal_lines
    if y > 5 and y < arena.shape[0] - 6
]



grid_image = arena.copy()

GREEN = (0, 255, 0)


for x in vertical_lines:

    cv2.line(
        grid_image,
        (int(x), 0),
        (int(x), arena.shape[0] - 1),
        GREEN,
        2
    )


for y in horizontal_lines:

    cv2.line(
        grid_image,
        (0, int(y)),
        (arena.shape[1] - 1, int(y)),
        GREEN,
        2
    )


# cv2.imwrite(
#     "arena_grid.jpg",
#     grid_image
# )

# PIPELINE 4

labeled_image = grid_image.copy()

FONT = cv2.FONT_HERSHEY_SIMPLEX



def column_name(number):

    name = ""

    number += 1

    while number > 0:

        number -= 1

        name = (
            chr(ord("A") + (number % 26))
            + name
        )

        number //= 26

    return name



for row, y in enumerate(horizontal_lines):

    for col, x in enumerate(vertical_lines):

        x = int(x)
        y = int(y)

        name = f"{column_name(col)}{row + 1}"


        cv2.circle(
            labeled_image,
            (x, y),
            4,
            (255, 255, 255),
            -1
        )


        (text_width, text_height), baseline = cv2.getTextSize(
            name,
            FONT,
            0.40,
            1
        )


        text_x = x + 5
        text_y = y + text_height + 5

        if text_x + text_width > labeled_image.shape[1]:

            text_x = x - text_width - 5

        if text_y + baseline > labeled_image.shape[0]:

            text_y = y - 5


        cv2.rectangle(
            labeled_image,
            (
                text_x - 2,
                text_y - text_height - 2
            ),
            (
                text_x + text_width + 2,
                text_y + baseline + 2
            ),
            (255, 255, 255),
            -1
        )


        cv2.putText(
            labeled_image,
            name,
            (text_x, text_y),
            FONT,
            0.40,
            (0, 0, 0),
            1,
            cv2.LINE_AA
        )



# cv2.imwrite(
#     "arena_labeled.jpg",
#     labeled_image
# )

# PIPELINE 5

hsv = cv2.cvtColor(
    arena,
    cv2.COLOR_BGR2HSV
)



red_lower_1 = np.array([0, 100, 100])
red_upper_1 = np.array([10, 255, 255])

red_lower_2 = np.array([170, 100, 100])
red_upper_2 = np.array([180, 255, 255])

red_mask_1 = cv2.inRange(
    hsv,
    red_lower_1,
    red_upper_1
)

red_mask_2 = cv2.inRange(
    hsv,
    red_lower_2,
    red_upper_2
)

red_mask = cv2.bitwise_or(
    red_mask_1,
    red_mask_2
)



yellow_lower = np.array([20, 100, 100])
yellow_upper = np.array([40, 255, 255])

yellow_mask = cv2.inRange(
    hsv,
    yellow_lower,
    yellow_upper
)



kernel = np.ones((5, 5), np.uint8)

red_mask = cv2.morphologyEx(
    red_mask,
    cv2.MORPH_OPEN,
    kernel
)

red_mask = cv2.morphologyEx(
    red_mask,
    cv2.MORPH_CLOSE,
    kernel
)

yellow_mask = cv2.morphologyEx(
    yellow_mask,
    cv2.MORPH_OPEN,
    kernel
)

yellow_mask = cv2.morphologyEx(
    yellow_mask,
    cv2.MORPH_CLOSE,
    kernel
)



red_contours, _ = cv2.findContours(
    red_mask,
    cv2.RETR_EXTERNAL,
    cv2.CHAIN_APPROX_SIMPLE
)

yellow_contours, _ = cv2.findContours(
    yellow_mask,
    cv2.RETR_EXTERNAL,
    cv2.CHAIN_APPROX_SIMPLE
)



MIN_AREA = 300

red_contours = [
    contour
    for contour in red_contours
    if cv2.contourArea(contour) >= MIN_AREA
]

yellow_contours = [
    contour
    for contour in yellow_contours
    if cv2.contourArea(contour) >= MIN_AREA
]



survivor_image = arena.copy()

for contour in red_contours:

    cv2.drawContours(
        survivor_image,
        [contour],
        -1,
        (255, 0, 0),
        3
    )


for contour in yellow_contours:

    cv2.drawContours(
        survivor_image,
        [contour],
        -1,
        (255, 0, 0),
        3
    )



# cv2.imwrite(
#     "survivor_outlines.jpg",
#     survivor_image
# )


# PIPELINE 6

center_image = survivor_image.copy()



all_survivors = []

for contour in red_contours:

    all_survivors.append(
        ("RED", contour)
    )

for contour in yellow_contours:

    all_survivors.append(
        ("YELLOW", contour)
    )



survivor_centers = []

for colour, contour in all_survivors:

    moments = cv2.moments(contour)

    denominator = max(
        moments["m00"],
        1e-10
    )

    center_x = (
        moments["m10"] /
        denominator
    )

    center_y = (
        moments["m01"] /
        denominator
    )

    center = (
        int(round(center_x)),
        int(round(center_y))
    )

    survivor_centers.append(
        (colour, center)
    )



for colour, center in survivor_centers:

    cv2.circle(
        center_image,
        center,
        6,
        (255, 0, 0),
        -1
    )



# cv2.imwrite(
#     "survivor_centers.jpg",
#     center_image
# )

# PIPELINE 7


pipeline7_image = center_image.copy()



for colour, center in survivor_centers:

    cx, cy = center

    nearest_x = min(
        vertical_lines,
        key=lambda x: abs(x - cx)
    )

    nearest_y = min(
        horizontal_lines,
        key=lambda y: abs(y - cy)
    )

    col = vertical_lines.index(nearest_x)
    row = horizontal_lines.index(nearest_y)

    intersection_name = (
        f"{column_name(col)}{row + 1}"
    )



    font = cv2.FONT_HERSHEY_SIMPLEX
    font_scale = 0.45
    thickness = 1

    (text_width, text_height), baseline = cv2.getTextSize(
        intersection_name,
        font,
        font_scale,
        thickness
    )

    text_x = cx + 8
    text_y = cy - 8

    if text_x + text_width > pipeline7_image.shape[1]:

        text_x = cx - text_width - 8

    if text_y - text_height < 0:

        text_y = cy + text_height + 8



    cv2.rectangle(
        pipeline7_image,
        (
            text_x - 3,
            text_y - text_height - 3
        ),
        (
            text_x + text_width + 3,
            text_y + baseline + 3
        ),
        (255, 255, 255),
        -1
    )



    cv2.putText(
        pipeline7_image,
        intersection_name,
        (text_x, text_y),
        font,
        font_scale,
        (0, 0, 0),
        thickness,
        cv2.LINE_AA
    )



# cv2.imwrite(
#     "pipeline7_output.jpg",
#     pipeline7_image
# )


image_name = os.path.splitext(
    os.path.basename(args.image)
)[0]

results_file = f"{image_name}_results.txt"


critical_survivors = []
stable_survivors = []



for colour, center in survivor_centers:

    cx, cy = center

    nearest_x = min(
        vertical_lines,
        key=lambda x: abs(x - cx)
    )

    nearest_y = min(
        horizontal_lines,
        key=lambda y: abs(y - cy)
    )

    col = vertical_lines.index(nearest_x)
    row = horizontal_lines.index(nearest_y)

    intersection_name = (
        f"{column_name(col)}{row + 1}"
    )



    if colour == "RED":

        critical_survivors.append(
            intersection_name
        )

    elif colour == "YELLOW":

        stable_survivors.append(
            intersection_name
        )



with open(results_file, "w") as file:

    file.write(
        f"Detected marker IDs: {detected_ids}\n\n"
    )

    file.write(
        "Critical Survivors: "
        + ", ".join(critical_survivors)
        + "\n"
    )

    file.write(
        "Stable Survivors: "
        + ", ".join(stable_survivors)
    )