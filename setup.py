from glob import glob
import os
from setuptools import find_packages, setup

package_name = 'two_wheel_bot'

setup(
    name=package_name,
    version='0.0.0',
    packages=find_packages(exclude=['test']),
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
        (os.path.join('share', package_name, 'urdf'), glob('urdf/*')),
        (os.path.join('share',package_name, 'launch'), glob('launch/*')),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='goldenlizard2468',
    maintainer_email='aksharpatel1715@gmail.com',
    description='A two-wheel bot that drives in a square.',
    license='MIT',
    extras_require={
        'test': [
            'pytest',
        ],
    },
    entry_points={
        'console_scripts': [
	    'square_driver = two_wheel_bot.square_driver:main',
        ],
    },
)
