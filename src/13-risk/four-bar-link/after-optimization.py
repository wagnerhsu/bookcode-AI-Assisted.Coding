# original code from https://github.com/remisalmon/4bar-bike-suspension-analysis
# changes Matthias Kofler + ChatGPT
import glob
import numpy as np
import matplotlib.pyplot as plt
import scipy.optimize as so
import os

# Functions
def points_4bar():  # Get linkage points coordinates from image
    points_labels = [
        'main pivot (lower link pivot)',
        'lower chainstay/seatstay pivot (lower link/rear triangle)',
        'high seatstay pivot (upper link/rear triangle)',
        'rocker pivot (upper link pivot)',
        'rear axle'
    ]
    points_xy = np.zeros((5, 2))  # (x,y) coordinates of the points

    for i, label in enumerate(points_labels):
        plt.title(f'Click {label}')
        points = plt.ginput(1)
        points_xy[i, :] = points[0]
        plt.scatter(points_xy[i, 0], points_xy[i, 1], color='r', marker='o')
        plt.draw()

    return points_xy

def l_4bar(points_xy):  # Find linkage lengths from points
    return np.linalg.norm(points_xy[1:] - points_xy[:-1], axis=1)

def config_4bar(points_xy):  # Find linkage configuration from points
    l1, l2, l3, l4 = l_4bar(points_xy)
    lpra = np.linalg.norm(points_xy[1, :] - points_xy[4, :])  # Distance from rear axle to lower chainstay/seatstay pivot
    lprap = int(round(100 * lpra / min([l1, l2, l3, l4])))  # lpra in % of shortest link

    if lprap < 20:
        return 'Split-pivot'
    elif lpra > max(l1, l3):
        return 'VPP' if points_xy[3, 1] < points_xy[2, 1] else 'DW-link/Maestro'
    else:
        return 'Linkage-driven single-pivot' if points_xy[4, 1] > points_xy[1, 1] else 'Horst-link'

def f_4bar(x, l1, l2, l3, l4, theta1, theta4):  # Vector loop function = [0, 0]
    theta2, theta3 = x
    return np.array([
        l1 * np.cos(theta1) + l2 * np.cos(theta2) + l3 * np.cos(theta3) + l4 * np.cos(theta4),
        l1 * np.sin(theta1) + l2 * np.sin(theta2) + l3 * np.sin(theta3) + l4 * np.sin(theta4)
    ])

def J_4bar(x, l1, l2, l3, l4, theta1, theta4):  # Jacobian of vector loop function f
    theta2, theta3 = x
    return np.array([
        [-l2 * np.sin(theta2), -l3 * np.sin(theta3)],
        [ l2 * np.cos(theta2),  l3 * np.cos(theta3)]
    ])

def angles_4bar(points_xy):  # Find angles between links
    diffs = points_xy[1:] - points_xy[:-1]
    return np.arctan2(diffs[:, 1], diffs[:, 0])

def new_angles_4bar(points_xy, theta1_new):  # Find links angles with new theta1
    l1, l2, l3, l4 = l_4bar(points_xy)
    theta1, theta2, theta3, theta4 = angles_4bar(points_xy)

    x0 = [theta2, theta3]  # Initial guess
    sol = so.root(f_4bar, x0, args=(l1, l2, l3, l4, theta1_new, theta4), jac=J_4bar)
    theta2_sol, theta3_sol = sol.x

    return [theta1_new, theta2_sol, theta3_sol, theta4]

def new_points_4bar(points_xy, angles_new):  # Find points coordinates with new theta1
    l1, l2, l3, l4 = l_4bar(points_xy)
    theta1_new, theta2_new = angles_new[:2]

    points_xy_new = np.zeros_like(points_xy)
    points_xy_new[0, :] = points_xy[0, :]
    points_xy_new[1, :] = points_xy_new[0, :] + [l1 * np.cos(theta1_new), l1 * np.sin(theta1_new)]
    points_xy_new[2, :] = points_xy_new[1, :] + [l2 * np.cos(theta2_new), l2 * np.sin(theta2_new)]
    points_xy_new[3, :] = points_xy[3, :]

    return points_xy_new

def ra_4bar(points_xy, points_xy_new, angles_new):  # Find rear axle coordinates from linkage points
    l1, l2, l3, l4 = l_4bar(points_xy)
    v2 = points_xy[2, :] - points_xy[1, :]
    vra = points_xy[4, :] - points_xy[1, :]
    l = np.linalg.norm(vra)

    if l == 0:
        l = 1

    cos_alpha = np.dot(v2, vra) / (l2 * l)
    sin_alpha = np.cross(v2, vra) / (l2 * l)
    alpha = np.arctan2(sin_alpha, cos_alpha)

    theta2_new = angles_new[1]
    return points_xy_new[1, :] + l * np.array([np.cos(theta2_new + alpha), np.sin(theta2_new + alpha)])

def ic_4bar(points_xy):  # Find coordinates of instant center of rotation = intersection of the 2 rotating links l1, l3
    a, b = np.diff(points_xy[:3, 1]) / np.diff(points_xy[:3, 0]), np.diff(points_xy[2:4, 1]) / np.diff(points_xy[2:4, 0])
    c, d = points_xy[0, 1] - a[0] * points_xy[0, 0], points_xy[2, 1] - b[0] * points_xy[2, 0]

    if a == b:
        return [-1, -1]
    else:
        x = (d - c) / (a[0] - b[0])
        return [x, a[0] * x + c]

def move_rear_axle(points_xy, total_distance, interval):
    theta1, theta2, theta3, theta4 = angles_4bar(points_xy)
    initial_ra = points_xy[4, :]
    ra_positions = []
    ic_positions = []
    distance_moved = 0

    for theta1_new in np.linspace(theta1, theta1 + np.radians(30), 1000):
        angles_new = new_angles_4bar(points_xy, theta1_new)
        points_xy_new = new_points_4bar(points_xy, angles_new)
        ra_xy = ra_4bar(points_xy, points_xy_new, angles_new)
        new_distance = np.linalg.norm(ra_xy - initial_ra)

        if new_distance >= distance_moved + interval:
            ra_positions.append((points_xy_new, ra_xy))
            ic_positions.append(ic_4bar(points_xy_new))
            distance_moved = new_distance

        if distance_moved >= total_distance:
            break

    return ra_positions, ic_positions

# Main
# Read and show image

# Path to the directory where the JPEG files are stored
directory_path = "/Users/matthiaskofler/Documents/programming"

# Use glob to find all JPEG files in the directory
image_files = glob.glob(os.path.join(directory_path, "*.jpeg"))

if not image_files:
    image_files = glob.glob(os.path.join(directory_path, "*.jpg"))

# Select the first JPEG file
image_file = image_files[0]  # Process only 1 image

image = plt.imread(image_file)
image = 0.2126 * image[:, :, 0] + 0.7152 * image[:, :, 1] + 0.0722 * image[:, :, 2]  # Convert RGB to grayscale

fig = plt.figure()
plt.imshow(image, cmap='gray')
xlim = plt.xlim()
ylim = plt.ylim()

# Get points coordinates on image
points_xy = points_4bar()

# Get linkage configuration
linkage_config = config_4bar(points_xy)

# Plot linkages
plt.title(linkage_config + ' linkage detected')
plt.plot([points_xy[0, 0], points_xy[1, 0]], [points_xy[0, 1], points_xy[1, 1]], color='r')
plt.plot([points_xy[1, 0], points_xy[2, 0]], [points_xy[1, 1], points_xy[2, 1]], color='r')
plt.plot([points_xy[2, 0], points_xy[3, 0]], [points_xy[2, 1], points_xy[3, 1]], color='r')
plt.plot([points_xy[3, 0], points_xy[0, 0]], [points_xy[3, 1], points_xy[0, 1]], color='r', linestyle='--')

# Calculate and plot instant center of rotation
ic_xy = ic_4bar(points_xy)

plt.scatter(ic_xy[0], ic_xy[1], color='b', marker='o')
plt.plot([points_xy[0, 0], ic_xy[0]], [points_xy[0, 1], ic_xy[1]], color='b', linestyle='--')
plt.plot([points_xy[3, 0], ic_xy[0]], [points_xy[3, 1], ic_xy[1]], color='b', linestyle='--')

# Specify the total movement and interval distance in mm for the rear axle
total_distance = 50  # Total movement distance in mm
interval = 5  # Interval distance in mm

# Calculate and plot rear axle and instant center of rotation paths
ra_positions, ic_positions = move_rear_axle(points_xy, total_distance, interval)

print(f"Rear axle moved {total_distance} mm in {interval} mm intervals")

# Plot all positions of the linkage and ICs
for (points_xy_new, ra_xy), ic_xy in zip(ra_positions, ic_positions):
    plt.plot([points_xy_new[0, 0], points_xy_new[1, 0]], [points_xy_new[0, 1], points_xy_new[1, 1]], color='g', alpha=0.3)
    plt.plot([points_xy_new[1, 0], points_xy_new[2, 0]], [points_xy_new[1, 1], points_xy_new[2, 1]], color='g', alpha=0.3)
    plt.plot([points_xy_new[2, 0], points_xy_new[3, 0]], [points_xy_new[2, 1], points_xy_new[3, 1]], color='g', alpha=0.3)
    plt.plot([points_xy_new[3, 0], points_xy_new[0, 0]], [points_xy_new[3, 1], points_xy_new[0, 1]], color='g', linestyle='--', alpha=0.3)
    plt.scatter(ra_xy[0], ra_xy[1], color='g', marker='o', alpha=0.3)
    plt.scatter(ic_xy[0], ic_xy[1], color='b', marker='x', alpha=0.3)

plt.xlim(xlim)
plt.ylim(ylim)

plt.savefig('/Users/matthiaskofler/Documents/programming/4bar_analysis_updated.png')
plt.show()
