#pragma once
namespace BetaDarkelStory {
void Process();
void Draw();
void Reset();
void NewGame();
void PrepareLoad(const char *filename);
bool UseLegacyCampaign();
bool IsActive();
bool IsScene(const char *name);
bool LoadScene(const char *name);
void PlaySceneAudio();
void StopSceneAudio();
void WriteProgress(const char *filename);
void LoadProgress(const char *filename);
}
