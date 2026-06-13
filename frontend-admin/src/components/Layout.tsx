import { Outlet } from "react-router-dom";
import { SidebarProvider, SidebarInset } from "@/components/ui/sidebar";
import { AppSidebar } from "./AppSidebar";
import AppTopBar from "./AppTopbar";

export function Layout() {
  return (
    <SidebarProvider>
      <AppSidebar />
      <SidebarInset className=" w-full h-svh">
        <AppTopBar />
        <section className=" flex flex-col w-full p-4 h-full overflow-hidden">
          <Outlet />
        </section>
      </SidebarInset>
    </SidebarProvider>
  );
}
