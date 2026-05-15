import { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import { useAuthStore } from "../store/useAuthStore";
import { getDashboard } from "../services/dashboardService";

import { UserLevelCard } from "../components/cards/UserLevelCard";
import { ScoreCard } from "../components/cards/ScoreCard";
import { InteractionsCard } from "../components/cards/InteractionsCard";
import { SalesAnalysisCard } from "../components/cards/SalesAnalysisCard";
import { DiamondBanner } from "../components/cards/DiamondBanner";

export default function Dashboard() {
  const { user } = useAuthStore();
  const navigate = useNavigate();
  const [dashboardData, setDashboardData] = useState(null);

  useEffect(() => {
    let isMounted = true;

    getDashboard().then((data) => {
      if (isMounted) setDashboardData(data);
    });

    return () => {
      isMounted = false;
    };
  }, []);

  if (!dashboardData) return null;

  return (
    <div className="px-4 py-4 flex flex-col gap-4 max-w-2xl mx-auto">
      
      <UserLevelCard 
        user={user} 
        stats={dashboardData.userStats} 
        onProfileClick={() => navigate("/profile")} 
      />

      <div className="grid grid-cols-2 gap-4">
        <ScoreCard score={dashboardData.userStats.score} />
        <InteractionsCard 
          interactions={dashboardData.userStats.interactions} 
          chartData={dashboardData.interactionsChart} 
        />
      </div>

      <SalesAnalysisCard 
        growth={dashboardData.userStats.salesGrowth} 
        chartData={dashboardData.salesChart} 
      />

      <DiamondBanner />
      
    </div>
  );
}
