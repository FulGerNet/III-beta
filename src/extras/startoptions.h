#pragma once

class CVehicle;
class CVector;

// Command line options such as -cheat, -spawncar, -teleport and -time, which act once the player can play
namespace StartOptions
{
	void AddCheat(const char *cheat);
	void SetCar(const char *modelName);
	void SetTeleport(const char *coordinates);
	void SetTime(const char *time);
	void Apply(void);
	void EnableStreamingTest(void);
	void TraceStreamingTest(const char *event, int id = -1);
#ifdef DEBUG
	// -pad control=value@milliseconds,... plays pad presses through the standard pad, for tests
	void SetPadFeed(const char *events);
	void FeedPad(void);
#endif
}

CVehicle *SpawnCarOnNearestRoad(int32 modelId);
CVehicle *SpawnCarInFrontOfPlayer(int32 modelId);
// Without a height, the player lands on the ground at x and y
void TeleportPlayer(CVector position, bool hasHeight);
