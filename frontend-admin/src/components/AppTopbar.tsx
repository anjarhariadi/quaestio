import { SidebarTrigger } from "@/components/ui/sidebar";
import { useLocation } from "react-router-dom";
import { groupedNavItems } from "./navItems";

const AppTopBar = () => {
  const location = useLocation();
  const currItem = groupedNavItems[location.pathname];
  const title = currItem && currItem.length > 0 ? currItem[0].label : "";
  return (
    <header className="sticky top-0 flex shrink-0 items-center gap-2 border-b bg-background px-4 py-2">
      <SidebarTrigger />
      <span className=" font-bold text-xl">{title}</span>
    </header>
  );
};

export default AppTopBar;
