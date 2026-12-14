from conan import ConanFile
from conan.errors import ConanInvalidConfiguration
from conan.tools.build import check_min_cppstd
from conan.tools.cmake import CMake, CMakeDeps, CMakeToolchain, cmake_layout
from conan.tools.files import copy, get, rmdir
from conan.tools.scm import Version
import os

required_conan_version = ">=2.1"


class MusymConan(ConanFile):
    name = "musym"
    description = "Symbolic integer arithmetic with reasoning under explicit facts"
    license = "Apache-2.0"
    url = "https://github.com/conan-io/conan-center-index"
    homepage = "https://github.com/tensordyne-ai/musym"
    topics = ("symbolic-computation", "computer-algebra", "presburger-arithmetic", "compiler")
    # Upstream builds only a shared library, so that all users in a process share its expression context and caches.
    package_type = "shared-library"
    settings = "os", "arch", "compiler", "build_type"

    @property
    def _compilers_minimum_version(self):
        # C++23 explicit object parameters. Clang 18 crashes compiling musym, and libstdc++ hides std::expected from it.
        return {"gcc": "14", "clang": "19", "apple-clang": "17"}

    def layout(self):
        cmake_layout(self, src_folder="src")

    def requirements(self):
        # Public headers specialize fmt::formatter
        self.requires("fmt/12.2.1", transitive_headers=True, transitive_libs=True)
        self.requires("isl/0.28")

    def validate(self):
        check_min_cppstd(self, 23)
        minimum_version = self._compilers_minimum_version.get(str(self.settings.compiler))
        if not minimum_version:
            raise ConanInvalidConfiguration(f"{self.ref} supports only GCC, Clang and Apple Clang")
        if Version(self.settings.compiler.version) < minimum_version:
            raise ConanInvalidConfiguration(f"{self.ref} requires {self.settings.compiler} {minimum_version} or later")
        # The core uses __int128 and assumes a 64-bit long
        if self.settings.os == "Windows" or self.settings.arch not in ("x86_64", "armv8", "armv8.3", "ppc64le", "ppc64", "riscv64", "s390x"):
            raise ConanInvalidConfiguration(f"{self.ref} requires a 64-bit LP64 platform")

    def build_requirements(self):
        self.tool_requires("cmake/[>=3.25 <5]")

    def source(self):
        get(self, **self.conan_data["sources"][self.version], strip_root=True)

    def generate(self):
        tc = CMakeToolchain(self)
        tc.cache_variables["MUSYM_BUILD_TESTS"] = False
        tc.generate()
        deps = CMakeDeps(self)
        deps.generate()

    def build(self):
        cmake = CMake(self)
        cmake.configure()
        cmake.build()

    def package(self):
        copy(self, "LICENSE", self.source_folder, os.path.join(self.package_folder, "licenses"))
        cmake = CMake(self)
        cmake.install()
        rmdir(self, os.path.join(self.package_folder, "lib", "cmake"))
        rmdir(self, os.path.join(self.package_folder, "share"))

    def package_info(self):
        self.cpp_info.set_property("cmake_file_name", "musym")
        self.cpp_info.set_property("cmake_target_name", "musym::musym")
        # Before 1.0, upstream's CMake package requires a matching minor version
        self.cpp_info.set_property("cmake_config_version_compat", "SameMinorVersion")
        self.cpp_info.libs = ["musym"]
