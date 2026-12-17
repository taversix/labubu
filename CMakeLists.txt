cmake_minimum_required(VERSION 3.0.2)
project(labubu)

find_package(catkin REQUIRED)

catkin_package()

catkin_install_python(PROGRAMS
  scripts/new_models_manager.py
  scripts/remote_rqt_connector.py
  scripts/rqt_screenshot_helper.py
  DESTINATION ${CATKIN_PACKAGE_BIN_DESTINATION}
)

install(PROGRAMS
  scripts/labubu.sh
  DESTINATION ${CATKIN_PACKAGE_BIN_DESTINATION}
)

install(DIRECTORY labubu_models
  DESTINATION ${CATKIN_PACKAGE_SHARE_DESTINATION}
)