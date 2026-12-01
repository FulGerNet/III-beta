#pragma once

class CCam;
extern float BetaFirstPersonFOV;
extern int8 BetaFirstPersonHeadBob;
bool BetaFirstPersonActive();
void BetaFirstPersonReset();
bool BetaFirstPersonAvailable();
void BetaFirstPersonUpdateState();
bool BetaFirstPersonProcess(CCam &cam);
