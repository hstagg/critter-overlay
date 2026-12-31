#include "critter_native.h"

#include <gdextension_interface.h>
#include <godot_cpp/core/class_db.hpp>
#include <godot_cpp/core/defs.hpp>
#include <godot_cpp/godot.hpp>

using namespace godot;

void initialize_critter_native(ModuleInitializationLevel p_level) {
	if (p_level != MODULE_INITIALIZATION_LEVEL_SCENE) {
		return;
	}
	GDREGISTER_CLASS(CritterNative);
}

void uninitialize_critter_native(ModuleInitializationLevel p_level) {
}

extern "C" {
// Which source this DLL was built from (SConstruct): build-v3.ps1 looks for it.
// Nothing calls it; exported, so that the linker keeps it.
GDE_EXPORT extern const char critter_native_source[] = "critter-native-source:" CRITTER_NATIVE_SOURCE;

GDExtensionBool GDE_EXPORT critter_native_init(GDExtensionInterfaceGetProcAddress p_get_proc_address, const GDExtensionClassLibraryPtr p_library, GDExtensionInitialization *r_initialization) {
	godot::GDExtensionBinding::InitObject init_obj(p_get_proc_address, p_library, r_initialization);
	init_obj.register_initializer(initialize_critter_native);
	init_obj.register_terminator(uninitialize_critter_native);
	init_obj.set_minimum_library_initialization_level(MODULE_INITIALIZATION_LEVEL_SCENE);
	return init_obj.init();
}
}
