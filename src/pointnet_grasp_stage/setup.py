from setuptools import setup, find_packages

setup(
    name='pointnet_grasp_stage',
    version='0.0.0',
    packages=find_packages(),
    install_requires=['setuptools'],
    zip_safe=True,
    author='diyuanqiongyu',
    author_email='diyuanqiongyu@example.com',
    description='PointNetGPD grasp stage for MoveIt Task Constructor',
    license='BSD-3-Clause',
    entry_points={
        'console_scripts': [
            'grasp_demo = pointnet_grasp_stage.grasp_demo:main',
        ],
    },
)
