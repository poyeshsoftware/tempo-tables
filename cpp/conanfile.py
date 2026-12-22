from conan import ConanFile
from conan.tools.files import copy
import os

class TempoRace(ConanFile):
    name = "tempo-race"
    version = "1.0.0"
    package_type = "header-library"
    license = "MIT"
    url = "https://github.com/poyeshsoftware/tempo-tables"
    description = "Compare independent discrete completion times with first-mover tie breaks"
    exports_sources = "include/*", "LICENSE"
    def package(self):
        copy(self, "*.hpp", self.source_folder, self.package_folder)
        copy(self, "LICENSE", self.source_folder, os.path.join(self.package_folder, "licenses"))
    def package_info(self):
        self.cpp_info.bindirs = []
        self.cpp_info.libdirs = []
