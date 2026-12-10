#pragma once

// CyDeal.h
// Python wrapper class for CvDeal

#ifndef CY_DEAL_H
#define CY_DEAL_H

class CvDeal;

class CyDeal
{

public:
	CyDeal(CvDeal* pDeal = NULL);
	virtual ~CyDeal();
	CvDeal* getDeal() const { return m_pDeal; }

	bool isNone();

	int getID() const;
	int getInitialGameTurn() const;
	int getFirstPlayer() const;
	int getSecondPlayer() const;
	int getLengthFirstTrades() const;
	int getLengthSecondTrades() const;
	TradeData* getFirstTrade(int i) const;
	TradeData* getSecondTrade(int i) const;

	void kill();
	// <!-- custom: The deal's cancel rules for Python, so SASPilot's 'deals' and 'canceldeal' read CvDeal's own.
	// 'deals' had copied the first turn plus PEACE_TREATY_LENGTH, without advc.034's shorter disengagement, and 'canceldeal' checked that copy before the window's isCancelable (the collector audit, 2026-11-29).
	// ePlayer -1 for NO_PLAYER. (Claude code Opus 5.5) -->
	int turnsToCancel(int ePlayer) const;
	bool isCancelable(int ePlayer) const;

protected:
	CvDeal* m_pDeal;
};

#endif
