from setuptools import find_packages, setup
import os
from glob import glob

package_name = 'turtlebot_gz'

setup(
    name=package_name,
    version='0.0.0',
    packages=find_packages(exclude=['test']),
    data_files=[
    ('share/ament_index/resource_index/packages',
        ['resource/' + package_name]),
    ('share/' + package_name, ['package.xml']),
    ('share/' + package_name + '/launch', glob('launch/*.launch.py')),
    ('share/' + package_name + '/models/turtlebot3_burger', glob('models/turtlebot3_burger/*')),
    ('share/' + package_name + '/urdf', glob('urdf/*.urdf')),
    ('share/' + package_name + '/worlds', glob('worlds/*.world')),
],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='yaghisvar',
    maintainer_email='yaghisvar@todo.todo',
    description='Multi-robot Turtlebot Gazebo setup',
    license='TODO: License declaration',
    extras_require={
        'test': ['pytest'],
    },
    entry_points={
        'console_scripts': [],
    },
)

