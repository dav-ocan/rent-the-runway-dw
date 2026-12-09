from datetime import date, timedelta
from sqlalchemy import create_engine, text
from sqlalchemy.exc import SQLAlchemyError
from app.core.config import settings
from app.repositories.demo import IncompatibleFilter


class WarehouseUnavailable(Exception):
    pass


class WarehouseRepository:
    """Lectura parcial de metadatos; métricas siguen bloqueadas hasta validación."""
    def __init__(self):
        self.engine = None

    def _query(self, sql, params=None):
        try:
            if self.engine is None:
                if not settings.database_url:
                    raise WarehouseUnavailable('DATABASE_URL no configurada.')
                self.engine = create_engine(settings.database_url, pool_pre_ping=True, connect_args={'connect_timeout': 5, 'options': '-c statement_timeout=15000 -c default_transaction_read_only=on'})
            with self.engine.connect() as connection:
                return [dict(row) for row in connection.execute(text(sql), params or {}).mappings()]
        except (SQLAlchemyError, ValueError, TypeError) as exc:
            raise WarehouseUnavailable('El Data Warehouse no está disponible.') from exc

    def source_info(self):
        r = self._query("""SELECT (SELECT min(fecha) FROM dw_v2.dim_tiempo) inicio,
          (SELECT max(fecha_snapshot) FROM dw_v2.hecho_inventario) corte,
          (SELECT max(fin) FROM dw_v2.etl_ejecucion WHERE estado='exitosa') carga""")[0]
        if not r['corte'] or not r['inicio']:
            raise WarehouseUnavailable('El Data Warehouse no tiene datos publicados.')
        return {'mode':'warehouse', 'as_of':r['corte'].isoformat(), 'coverage_start':r['inicio'].isoformat(),
                'synthetic':True, 'source':'DW V2: datos sintéticos de proyecto',
                'etl_last_run':r['carga'].isoformat() if r['carga'] else None, 'inventory_snapshot':r['corte'].isoformat()}

    def options(self):
        info = self.source_info()
        def values(sql):
            return [r['value'] for r in self._query(sql) if r['value'] is not None]
        dimensions = {
            'designer': values('SELECT DISTINCT disenador value FROM dw_v2.dim_prenda ORDER BY value'),
            'style': [{'value':str(r['id']), 'label':r['name']} for r in self._query('SELECT DISTINCT id_estilo id,estilo name FROM dw_v2.dim_prenda WHERE id_estilo IS NOT NULL ORDER BY name')],
            'category': [{'value':str(r['id']), 'label':r['name']} for r in self._query('SELECT id_categoria id,nombre name FROM dw_v2.dim_categoria ORDER BY name')],
            'size':values('SELECT DISTINCT nombre_talla value FROM dw_v2.dim_prenda ORDER BY value'),
            'plan':values('SELECT DISTINCT nombre value FROM dw_v2.dim_plan ORDER BY value'),
            'city':values('SELECT DISTINCT ciudad value FROM dw_v2.dim_geografia ORDER BY value'),
            'state':values('SELECT DISTINCT estado value FROM dw_v2.dim_geografia ORDER BY value'),
            'center':values('SELECT DISTINCT nombre value FROM dw_v2.dim_centro ORDER BY value'),
            'inventory_status':values('SELECT DISTINCT estado value FROM analytics_v2.inventario_ultimo_snapshot ORDER BY value')}
        return {'modalities':['Suscripción','Alquiler único','Compra'], 'start':info['coverage_start'], 'end':info['as_of'], 'dimensions':dimensions}
    def _unavailable(self, *args, **kwargs):
        raise WarehouseUnavailable('El Data Warehouse todavía no está integrado. Consulte al equipo.')

    def _summary(self, start, end, modality, dims, grain):
        params = {'start':start, 'end':end, 'modality': {'Suscripción':'suscripcion','Alquiler único':'alquiler_unico','Compra':'compra'}.get(modality),
                  **{key:dims.get(key) for key in ('designer','style','size','category','plan','city','state','center','inventory_status')}}
        product = any(dims.get(k) for k in ('designer','style','size','category'))
        # Cada hecho se agrega por separado. EXISTS filtra pedidos sin multiplicarlos.
        product_where = "(CAST(:designer AS text) IS NULL OR pr.disenador=:designer) AND (CAST(:style AS text) IS NULL OR CAST(pr.id_estilo AS text)=:style) AND (CAST(:size AS text) IS NULL OR pr.nombre_talla=:size) AND (CAST(:category AS text) IS NULL OR EXISTS (SELECT 1 FROM dw_v2.puente_estilo_categoria pc WHERE pc.id_estilo=pr.id_estilo AND CAST(pc.id_categoria AS text)=:category))"
        order_where = "(CAST(:modality AS text) IS NULL OR o.tipo_pedido=:modality) AND (CAST(:plan AS text) IS NULL OR pl.nombre=:plan) AND (CAST(:city AS text) IS NULL OR g.ciudad=:city) AND (CAST(:state AS text) IS NULL OR g.estado=:state)"
        product_order = f"EXISTS (SELECT 1 FROM dw_v2.hecho_linea_pedido lx JOIN dw_v2.dim_prenda pr ON pr.id_talla=lx.id_talla WHERE lx.id_pedido=o.id_pedido AND {product_where})" if product else 'TRUE'
        cte = f"""WITH orders_all AS (SELECT o.*,pl.nombre plan,g.ciudad,g.estado FROM dw_v2.hecho_pedido o
            LEFT JOIN dw_v2.dim_plan pl ON pl.id_plan=o.id_plan LEFT JOIN dw_v2.dim_geografia g ON g.id_geografia=o.id_geografia
            WHERE {order_where} AND {product_order}),
          orders AS (SELECT * FROM orders_all WHERE fecha_creacion BETWEEN CAST(:start AS date) AND CAST(:end AS date)),
          lines AS (SELECT l.*,pr.id_estilo,pr.estilo,pr.disenador,pr.nombre_talla FROM dw_v2.hecho_linea_pedido l
            JOIN orders o ON o.id_pedido=l.id_pedido JOIN dw_v2.dim_prenda pr ON pr.id_talla=l.id_talla WHERE {product_where}),
          inv AS (SELECT i.*,pr.estilo,pr.disenador,pr.nombre_talla,ce.nombre centro FROM analytics_v2.inventario_ultimo_snapshot i
            JOIN dw_v2.dim_prenda pr ON pr.id_talla=i.id_talla LEFT JOIN dw_v2.dim_centro ce ON ce.id_centro=i.id_centro
            WHERE {product_where} AND (CAST(:center AS text) IS NULL OR ce.nombre=:center) AND (CAST(:inventory_status AS text) IS NULL OR i.estado=:inventory_status)),
          payments AS (SELECT p.* FROM dw_v2.hecho_pago p WHERE p.fecha_pago BETWEEN CAST(:start AS date) AND CAST(:end AS date)
            AND p.estado='completado' AND p.monto_reconocido IS NOT NULL AND
            (p.id_pedido IN (SELECT id_pedido FROM orders_all) OR (p.id_pedido IS NULL AND CAST(:modality AS text) IS NULL AND CAST(:plan AS text) IS NULL AND CAST(:city AS text) IS NULL AND CAST(:state AS text) IS NULL)))"""
        def query(sql):
            return self._query(cte+' '+sql,params)
        o=query("SELECT count(*) n,count(DISTINCT id_cliente) clientes FROM orders")[0]
        freq=query("SELECT id_cliente,count(*) n FROM orders WHERE id_cliente IS NOT NULL GROUP BY id_cliente")
        l=query("SELECT count(*) n,coalesce(sum(cantidad_asignada),0) asignadas,coalesce(sum(cantidad_cancelada),0) canceladas,count(*) FILTER (WHERE talla_respaldo) respaldos FROM lines")[0]
        inv=query("SELECT estado,count(*) n FROM inv GROUP BY estado")
        estados={x['estado']:x['n'] for x in inv}; total=sum(estados.values()); available=estados.get('disponible',0)
        operativo=sum(estados.get(s,0) for s in ('disponible','reservada','en_transito','limpieza'))
        pay=query("SELECT coalesce(sum(monto_reconocido),0) monto,coalesce(sum(monto_reconocido) FILTER (WHERE id_pedido IN (SELECT id_pedido FROM orders)),0) vinculado,count(DISTINCT id_pedido) FILTER (WHERE id_pedido IN (SELECT id_pedido FROM orders)) pedidos_pagados FROM payments")[0]
        new=query("SELECT count(*) n FROM (SELECT id_cliente,min(fecha_creacion) primera FROM dw_v2.hecho_pedido GROUP BY id_cliente) f WHERE primera BETWEEN CAST(:start AS date) AND CAST(:end AS date) AND id_cliente IN (SELECT id_cliente FROM orders)")[0]['n']
        metrics={'revenue': None if product else float(pay['monto']), 'orders':o['n'], 'customers':o['clientes'], 'garments':l['n'],
                 'assigned':int(l['asignadas']), 'cancelled':int(l['canceladas']), 'backup':l['respaldos'], 'assignment_rate':float(l['asignadas'])/l['n']*100 if l['n'] else None, 'cancellation_rate':float(l['canceladas'])/l['n']*100 if l['n'] else None, 'available':available,
                 'availability_rate':available/operativo*100 if operativo else None, 'inventory_total':total,
                 'reserved':estados.get('reservada',0),'transit':estados.get('en_transito',0),'cleaning':estados.get('limpieza',0),
                 'sold':estados.get('vendida',0),'retired':estados.get('retirada',0),
                 'average_ticket':None if product or not pay['pedidos_pagados'] else float(pay['vinculado'])/pay['pedidos_pagados'],
                 'returning':sum(r['n']>=2 for r in freq),'new_customers':new,'frequency':o['n']/o['clientes'] if o['clientes'] else None}
        def rank(sql):
            return [{'label':str(r['label'] or 'Sin información'),'value':r['value']} for r in query(sql)]
        limits=' ORDER BY value DESC,label LIMIT 10'
        modalities=rank("SELECT CASE tipo_pedido WHEN 'suscripcion' THEN 'Suscripción' WHEN 'alquiler_unico' THEN 'Alquiler único' WHEN 'compra' THEN 'Compra' ELSE tipo_pedido END label,count(*) value FROM orders GROUP BY 1"+limits)
        designers=rank('SELECT disenador label,count(*) value FROM lines GROUP BY 1'+limits)
        styles=rank('SELECT estilo label,count(*) value FROM lines GROUP BY 1'+limits)
        sizes=rank('SELECT nombre_talla label,count(*) value FROM lines GROUP BY 1'+limits)
        categories=rank('SELECT c.nombre label,count(*) value FROM lines l JOIN dw_v2.puente_estilo_categoria pc ON pc.id_estilo=l.id_estilo JOIN dw_v2.dim_categoria c ON c.id_categoria=pc.id_categoria GROUP BY 1'+limits)
        plans=rank("SELECT coalesce(plan,'Sin plan asociado') label,count(*) value FROM orders GROUP BY 1"+limits)
        locations=rank("SELECT ciudad label,count(*) value FROM orders GROUP BY 1"+limits)
        geographic_states=rank("SELECT estado label,count(*) value FROM orders GROUP BY 1"+limits)
        top=rank("SELECT c.codigo_anonimo label,count(*) value FROM orders o JOIN dw_v2.dim_cliente c ON c.id_cliente=o.id_cliente GROUP BY 1"+limits)
        invstates=rank("SELECT CASE estado WHEN 'disponible' THEN 'Disponible' WHEN 'reservada' THEN 'Reservada' WHEN 'en_transito' THEN 'En tránsito' WHEN 'limpieza' THEN 'Limpieza' WHEN 'vendida' THEN 'Vendida' WHEN 'retirada' THEN 'Retirada' ELSE estado END label,count(*) value FROM inv GROUP BY 1"+limits)
        invcenters=rank('SELECT centro label,count(*) value FROM inv GROUP BY 1'+limits)
        invsizes=rank('SELECT nombre_talla label,count(*) value FROM inv GROUP BY 1'+limits)
        invstyles=rank("SELECT estilo label,count(*) value FROM inv WHERE estado='disponible' GROUP BY 1"+limits)
        invdesigners=rank("SELECT disenador label,count(*) value FROM inv WHERE estado='disponible' GROUP BY 1"+limits)
        fmt={'year':'YYYY','quarter':'YYYY-"Q"Q','month':'YYYY-MM','day':'YYYY-MM-DD'}[grain]
        order_series=query(f"SELECT to_char(fecha_creacion,'{fmt}') label,count(*) orders,count(DISTINCT id_cliente) customers FROM orders GROUP BY 1 ORDER BY 1")
        pay_series={} if product else {r['label']:float(r['value']) for r in query(f"SELECT to_char(fecha_pago,'{fmt}') label,sum(monto_reconocido) value FROM payments GROUP BY 1")}
        first=query(f"SELECT to_char(o.fecha_creacion,'{fmt}') label,count(DISTINCT o.id_cliente) FILTER (WHERE to_char(f.primera,'{fmt}')=to_char(o.fecha_creacion,'{fmt}')) first_observed FROM orders o JOIN (SELECT id_cliente,min(fecha_creacion) primera FROM dw_v2.hecho_pedido GROUP BY 1) f ON f.id_cliente=o.id_cliente GROUP BY 1")
        firstmap={r['label']:r['first_observed'] for r in first}
        monthly=[{'label':r['label'],'orders':r['orders'],'customers':r['customers'],'revenue':None if product else pay_series.pop(r['label'],0),'first_observed':firstmap.get(r['label'],0),'previously_observed':r['customers']-firstmap.get(r['label'],0)} for r in order_series]
        monthly += [{'label':k,'orders':0,'customers':0,'revenue':v,'first_observed':0,'previously_observed':0} for k,v in pay_series.items()]
        return {'metrics':metrics,'monthly':sorted(monthly,key=lambda r:r['label']), 'modalities':modalities,'designers':designers,'styles':styles,'sizes':sizes,'categories':categories,'plans':plans,'locations':locations,'states':geographic_states,'top_customers':top,
                'frequency_segments':[{'label':'1 pedido','value':sum(r['n']==1 for r in freq)},{'label':'2–3 pedidos','value':sum(2<=r['n']<=3 for r in freq)},{'label':'4 o más pedidos','value':sum(r['n']>=4 for r in freq)}],
                'inventory_states':invstates,'inventory_centers':invcenters,'inventory_sizes':invsizes,'inventory_styles':invstyles,'inventory_designers':invdesigners,
                'payment_summary':[] if product else [{'label':'Cobros completados','value':float(pay['monto'])}], 'incompatible':['revenue','average_ticket'] if product else []}

    def analytics(self,start,end,modality,dimensions,comparison,time_grain):
        begin,finish=date.fromisoformat(start),date.fromisoformat(end)
        if comparison=='year':
            def prev(d):
                try: return d.replace(year=d.year-1)
                except ValueError: return d.replace(year=d.year-1,day=28)
            a,b=prev(begin),prev(finish)
        else:
            b=begin-timedelta(days=1); a=b-timedelta(days=(finish-begin).days)
        info=self.source_info(); covered=start>=info['coverage_start'] and end<=info['as_of']; comparable=covered and a.isoformat()>=info['coverage_start'] and b.isoformat()<=info['as_of']
        current=self._summary(start,end,modality,dimensions,time_grain)
        previous=self._summary(a.isoformat(),b.isoformat(),modality,dimensions,time_grain) if comparable else None
        snapshots={'available','availability_rate','inventory_total','reserved','transit','cleaning','sold','retired'}
        current['comparison']={k:((v-previous['metrics'][k])/previous['metrics'][k]*100 if previous and v is not None and previous['metrics'][k] not in (0,None) else None) for k,v in current['metrics'].items() if k not in snapshots}
        current['previous_period']={'start':a.isoformat(),'end':b.isoformat(),'kind':comparison,'covered':comparable}; current['current_period_covered']=covered
        if not covered:
            for k in current['metrics']:
                if k not in snapshots: current['metrics'][k]=None
            for k in ('monthly','modalities','designers','styles','sizes','categories','plans','locations','states','top_customers','frequency_segments','payment_summary'): current[k]=[]
        return current

    def explore(self,dataset,start,end,modality,dimensions,search,sort,direction,offset,limit):
        allowed={'orders':['id','date','customer_id','modality','plan'], 'lines':['id','order_id','style_id','size','quantity','status','backup_size'],
                 'payments':['id','order_id','customer_id','date','amount_cents','kind','status'],
                 'customers':['id','city','state','plan'], 'inventory':['id','style_id','size','center','status','snapshot']}
        if dataset not in allowed or sort not in allowed[dataset] or direction not in ('asc','desc'):
            raise ValueError('Orden o dataset no permitido')
        product=any(dimensions.get(k) for k in ('designer','style','size','category'))
        if dataset=='payments' and product:
            raise IncompatibleFilter('No se pueden atribuir pagos a prendas. Quite los filtros de diseñador, estilo y talla.')
        params={'start':start,'end':end,'modality':{'Suscripción':'suscripcion','Alquiler único':'alquiler_unico','Compra':'compra'}.get(modality),
                **{k:dimensions.get(k) for k in ('designer','style','size','category','plan','city','state','center','inventory_status')},
                'search':search,'offset':offset,'limit':limit}
        product_where="(CAST(:designer AS text) IS NULL OR pr.disenador=:designer) AND (CAST(:style AS text) IS NULL OR CAST(pr.id_estilo AS text)=:style) AND (CAST(:size AS text) IS NULL OR pr.nombre_talla=:size) AND (CAST(:category AS text) IS NULL OR EXISTS (SELECT 1 FROM dw_v2.puente_estilo_categoria pc WHERE pc.id_estilo=pr.id_estilo AND CAST(pc.id_categoria AS text)=:category))"
        order_where="(CAST(:modality AS text) IS NULL OR o.tipo_pedido=:modality) AND (CAST(:plan AS text) IS NULL OR pl.nombre=:plan) AND (CAST(:city AS text) IS NULL OR g.ciudad=:city) AND (CAST(:state AS text) IS NULL OR g.estado=:state)"
        exists=f"AND EXISTS (SELECT 1 FROM dw_v2.hecho_linea_pedido lx JOIN dw_v2.dim_prenda pr ON pr.id_talla=lx.id_talla WHERE lx.id_pedido=o.id_pedido AND {product_where})" if product else ''
        cte=f"""WITH orders_all AS (SELECT o.*,pl.nombre plan,g.ciudad,g.estado FROM dw_v2.hecho_pedido o LEFT JOIN dw_v2.dim_plan pl ON pl.id_plan=o.id_plan LEFT JOIN dw_v2.dim_geografia g ON g.id_geografia=o.id_geografia WHERE {order_where} {exists}), orders AS (SELECT * FROM orders_all WHERE fecha_creacion BETWEEN CAST(:start AS date) AND CAST(:end AS date)) """
        sql={
            'orders':"SELECT id_pedido id,fecha_creacion date,id_cliente customer_id,CASE tipo_pedido WHEN 'suscripcion' THEN 'Suscripción' WHEN 'alquiler_unico' THEN 'Alquiler único' WHEN 'compra' THEN 'Compra' ELSE tipo_pedido END modality,plan FROM orders",
            'lines':f"SELECT l.id_linea id,l.id_pedido order_id,pr.id_estilo style_id,pr.nombre_talla size,l.cantidad_solicitada quantity,l.estado_linea status,l.talla_respaldo backup_size FROM dw_v2.hecho_linea_pedido l JOIN orders o ON o.id_pedido=l.id_pedido JOIN dw_v2.dim_prenda pr ON pr.id_talla=l.id_talla WHERE {product_where}",
            'payments':"SELECT p.id_pago id,p.id_pedido order_id,p.id_cliente customer_id,p.fecha_pago date,CAST(p.monto_original*100 AS bigint) amount_cents,p.concepto kind,p.estado status FROM dw_v2.hecho_pago p WHERE p.fecha_pago BETWEEN CAST(:start AS date) AND CAST(:end AS date) AND (p.id_pedido IN (SELECT id_pedido FROM orders_all) OR (p.id_pedido IS NULL AND CAST(:modality AS text) IS NULL AND CAST(:plan AS text) IS NULL AND CAST(:city AS text) IS NULL AND CAST(:state AS text) IS NULL))",
            'customers':"SELECT c.codigo_anonimo id,NULL::text city,NULL::text state,NULL::text plan FROM dw_v2.dim_cliente c WHERE c.id_cliente IN (SELECT id_cliente FROM orders)",
            'inventory':f"SELECT i.id_unidad_fisica id,pr.id_estilo style_id,pr.nombre_talla size,ce.nombre center,i.estado status,i.fecha_snapshot snapshot FROM analytics_v2.inventario_ultimo_snapshot i JOIN dw_v2.dim_prenda pr ON pr.id_talla=i.id_talla LEFT JOIN dw_v2.dim_centro ce ON ce.id_centro=i.id_centro WHERE {product_where} AND (CAST(:center AS text) IS NULL OR ce.nombre=:center) AND (CAST(:inventory_status AS text) IS NULL OR i.estado=:inventory_status)"
        }[dataset]
        base=cte+' , rows AS ('+sql+") SELECT * FROM rows WHERE CAST(:search AS text)='' OR CAST(row_to_json(rows) AS text) ILIKE '%' || :search || '%'"
        count=self._query('SELECT count(*) n FROM ('+base+') q',params)[0]['n']
        rows=self._query(base+f' ORDER BY "{sort}" {direction.upper()} NULLS LAST LIMIT :limit OFFSET :offset',params)
        for row in rows:
            for k,v in row.items():
                if isinstance(v,date): row[k]=v.isoformat()
        return rows,count
