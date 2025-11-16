import numpy as np

# original function
def J_4bar_before(x, l1, l2, l3, l4, theta1, theta4):  # Jacobian of vector loop function f
    theta2 = x[0]
    theta3 = x[1]

    J = np.zeros((2, 2))

    J[0, 0] = l1 * np.cos(theta1) - l2 * np.sin(theta2) + l3 * np.cos(theta3) + l4 * np.cos(theta4)
    J[0, 1] = l1 * np.cos(theta1) + l2 * np.cos(theta2) - l3 * np.sin(theta3) + l4 * np.cos(theta4)
    J[1, 0] = l1 * np.sin(theta1) + l2 * np.cos(theta2) + l3 * np.sin(theta3) + l4 * np.sin(theta4)
    J[1, 1] = l1 * np.sin(theta1) + l2 * np.sin(theta2) + l3 * np.cos(theta3) + l4 * np.sin(theta4)

    return J

# 'optimized' function
def J_4bar_after(x, l1, l2, l3, l4, theta1, theta4):  # Jacobian of vector loop function f
    theta2, theta3 = x
    return np.array([
        [-l2 * np.sin(theta2), -l3 * np.sin(theta3)],
        [ l2 * np.cos(theta2),  l3 * np.cos(theta3)]
    ])

# test with random data
x = [np.radians(25), np.radians(45)]
l1, l2, l3, l4 = 4, 3, 2, 5
theta1, theta4 = np.radians(30), np.radians(60)

print("Original function:")
print(J_4bar_before(x, l1, l2, l3, l4, theta1, theta4))

print("Optimized function:")
print(J_4bar_after(x, l1, l2, l3, l4, theta1, theta4))

