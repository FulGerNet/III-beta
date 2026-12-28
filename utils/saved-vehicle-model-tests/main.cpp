#include <cstdio>
#include <cstdlib>
#include <initializer_list>
#include "SavedVehicleModel.h"
CBaseModelInfo *CModelInfo::models[MODELINFOSIZE];
static void check(bool result,const char *label) {
 if(!result) { std::fprintf(stderr,"FAIL: %s\n",label);std::exit(1); }
}
int main() {
 CVehicleModelInfo car{{MITYPE_VEHICLE},VEHICLE_TYPE_CAR};
 CVehicleModelInfo boat{{MITYPE_VEHICLE},VEHICLE_TYPE_BOAT};
 CVehicleModelInfo plane{{MITYPE_VEHICLE},VEHICLE_TYPE_PLANE};
 CBaseModelInfo object{MITYPE_SIMPLE};
 CModelInfo::models[91]=&car;CModelInfo::models[154]=&car;
 CModelInfo::models[142]=&boat;CModelInfo::models[126]=&plane;CModelInfo::models[250]=&object;
 check(Re3SavedVehicleModel(155,false)==MI_IDAHO,"removed addon slot loads a retail car instead of requesting a null model");
 check(Re3SavedVehicleModel(91,false)==91 && Re3SavedVehicleModel(154,false)==154,"existing vehicle IDs and original van remain unchanged");
 check(Re3SavedVehicleModel(126,false)==126,"Dodo retains its automobile save representation");
 check(Re3SavedVehicleModel(142,true)==142,"valid saved boats stay boats");
 check(Re3SavedVehicleModel(155,true)==MI_SPEEDER,"missing boat model uses a boat fallback");
 check(Re3SavedVehicleModel(91,true)==MI_SPEEDER && Re3SavedVehicleModel(142,false)==MI_IDAHO,"incompatible saved types cannot construct the wrong vehicle class");
 check(Re3SavedVehicleModel(250,false)==MI_IDAHO,"nonvehicle models are rejected");
 for(int id:{-1,MODELINFOSIZE,999999})check(Re3SavedVehicleModel(id,false)==MI_IDAHO,"invalid indices are checked before model-table access");
 std::puts("PASS: production saved-vehicle resolver preserves valid models, supports the Dodo, and replaces removed or invalid car/boat IDs safely.");
}
