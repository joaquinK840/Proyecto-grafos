from fastapi import FastAPI

if __package__:
    from .controllers.error_handler import register_exception_handlers
    from .controllers.elevated_graph_controller import router as elevated_graph_router
    from .controllers.graph_controller import router as graph_router
    from .controllers.scenario_controller import router as scenario_router
    from .controllers.simulation_controller import router as simulation_router
else:
    from controllers.error_handler import register_exception_handlers
    from controllers.elevated_graph_controller import router as elevated_graph_router
    from controllers.graph_controller import router as graph_router
    from controllers.scenario_controller import router as scenario_router
    from controllers.simulation_controller import router as simulation_router


app = FastAPI(
    title="API de grafos",
    description="API en memoria para cargar escenarios, consultar los grafos GE y GM "
                "y simular el enfrentamiento con el reloj lógico.",
    version="1.0.0",
)

register_exception_handlers(app)
app.include_router(scenario_router)
app.include_router(elevated_graph_router)
app.include_router(graph_router)
app.include_router(simulation_router)
